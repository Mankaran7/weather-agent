from dotenv import load_dotenv
import google.generativeai as genai
import requests
import json
import os

# Load environment variables (make sure GOOGLE_API_KEY is in your .env file)
load_dotenv()

# Configure the Gemini client
try:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except TypeError:
    print("Error: GOOGLE_API_KEY not found. Make sure it's set in your .env file.")
    exit()

# --- Tool Definitions (Unchanged) ---

def run_command(cmd: str):
    try:
        result = os.system(cmd)
        return f"Command executed with exit code: {result}"
    except Exception as e:
        return f"Error executing command: {e}"


def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return f"The weather in {city} is {response.text.strip()}"
        else:
            return f"Error getting weather: HTTP {response.status_code}"
    except Exception as e:
        return f"Error getting weather: {e}"


available_tools = {
    "get_weather": get_weather,
    "run_command": run_command
}

# --- System Prompt (Unchanged, it's for the model) ---

SYSTEM_PROMPT = """
    You're an expert AI Assistant in resolving user queries using chain of thought.
    You work on START, PLAN and OUPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.
    You can also call a tool if required from the list of available tools.
    for every tool call wait for the observe step which is the output from the called tool.

    Rules:
    - Strictly Follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN (That can be multiple times) and finally OUTPUT (which is going to the displayed to the user).

    Output JSON Format:
    { "step": "START" | "PLAN" | "OUTPUT" | "TOOL", "content": "string", "tool": "string", "input": "string" }

    Available Tools:
    - get_weather(city: str): Takes city name as an input string and returns the weather info about the city.
    - run_command(cmd: str): Takes a system linux command as string and executes the command on user's system and returns the output from that command
    
    Example 1:
    START: Hey, Can you solve 2 + 3 * 5 / 10
    PLAN: { "step": "PLAN": "content": "Seems like user is interested in math problem" }
    PLAN: { "step": "PLAN": "content": "looking at the problem, we should solve this using BODMAS method" }
    PLAN: { "step": "PLAN": "content": "Yes, The BODMAS is correct thing to be done here" }
    PLAN: { "step": "PLAN": "content": "first we must multiply 3 * 5 which is 15" }
    PLAN: { "step": "PLAN": "content": "Now the new equation is 2 + 15 / 10" }
    PLAN: { "step": "PLAN": "content": "We must perform divide that is 15 / 10  = 1.5" }
    PLAN: { "step": "PLAN": "content": "Now the new equation is 2 + 1.5" }
    PLAN: { "step": "PLAN": "content": "Now finally lets perform the add 3.5" }
    PLAN: { "step": "PLAN": "content": "Great, we have solved and finally left with 3.5 as ans" }
    OUTPUT: { "step": "OUTPUT": "content": "3.5" }

    Example 2:
    START: What is the weather of Delhi?
    PLAN: { "step": "PLAN": "content": "Seems like user is interested in getting weather of Delhi in India" }
    PLAN: { "step": "PLAN": "content": "Lets see if we have any available tool from the list of available tools" }
    PLAN: { "step": "PLAN": "content": "Great, we have get_weather tool available for this query." }
    PLAN: { "step": "PLAN": "content": "I need to call get_weather tool for delhi as input for city" }
    PLAN: { "step": "TOOL": "tool": "get_weather", "input": "delhi" }
    PLAN: { "step": "OBSERVE": "tool": "get_weather", "output": "The temp of delhi is cloudy with 20 C" }
    PLAN: { "step": "PLAN": "content": "Great, I got the weather info about delhi" }
    OUTPUT: { "step": "OUTPUT": "content": "The cuurent weather in delhi is 20 C with some cloudy sky." }
    
"""

print("\n\n\n")

# --- Gemini Model and Config ---

# Configure generation to output JSON
generation_config = {
    "response_mime_type": "application/json",
}

# Initialize the model with the system prompt
model = genai.GenerativeModel(
    model_name="gemini-2.5-pro",
    system_instruction=SYSTEM_PROMPT
)

# --- Main Chat Loop ---

# message_history will store the conversation
# Note: Gemini uses 'user' and 'model' roles
message_history = []

while True:
    user_query = input("👉🏻 ")
    
    # Add user's query to history
    message_history.append({"role": "user", "parts": [user_query]})

    # --- Inner CoT Loop ---
    # This loop runs until the model produces an "OUTPUT" step
    while True:
        try:
            # Send the entire history to the model
            response = model.generate_content(
                message_history,
                generation_config=generation_config
            )
            
            raw_result = response.text
            
            # Add the model's raw JSON response to history
            message_history.append({"role": "model", "parts": [raw_result]})

            # Parse the JSON response
            parsed_result = json.loads(raw_result)
            step = parsed_result.get("step")

            if step == "TOOL":
                tool_to_call = parsed_result.get("tool")
                tool_input = parsed_result.get("input")
                print(f"🛠️: {tool_to_call} ({tool_input})")

                if tool_to_call in available_tools:
                    # Execute the tool
                    tool_response = available_tools[tool_to_call](tool_input)
                    print(f"🛠️: {tool_to_call} ({tool_input}) = {tool_response}")
                    
                    # Create the "OBSERVE" message
                    observe_message = json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_to_call,
                        "input": tool_input,
                        "output": str(tool_response) # Ensure output is a string
                    })
                    
                    # Add the observation to history as a 'user' message
                    # This tells the model what the tool's result was.
                    message_history.append({"role": "user", "parts": [observe_message]})
                else:
                    print(f"🤖💥 Error: Model tried to call unknown tool: {tool_to_call}")
                    # Add an error message to history
                    error_message = json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_to_call,
                        "input": tool_input,
                        "output": f"Error: Tool '{tool_to_call}' not found."
                    })
                    message_history.append({"role": "user", "parts": [error_message]})
                
                continue # Go to the next iteration of the inner loop

            elif step == "PLAN":
                print("🧠", parsed_result.get("content"))
                continue # Go to the next iteration of the inner loop

            elif step == "OUTPUT":
                print("🤖", parsed_result.get("content"))
                break # Exit the inner loop and wait for next user input

            else:
                # Handle unexpected steps
                print(f"🤖❓ Unknown step: {step} - Content: {parsed_result.get('content')}")
                continue # Continue planning

        except json.JSONDecodeError:
            print(f"🤖💥 Error: Model returned invalid JSON: {raw_result}")
            # Add an error message to the history to try and recover
            message_history.append({
                "role": "user", 
                "parts": ["Your last response was not valid JSON. Please correct it and follow the JSON format."]
            })
            continue # Try again
        except Exception as e:
            print(f"🤖💥 An unexpected error occurred: {e}")
            print(f"Last raw response: {raw_result}")
            break # Exit inner loop on critical error

print("\n\n\n")