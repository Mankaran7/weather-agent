import streamlit as st
import json
import os
from dotenv import load_dotenv
import google.generativeai as genai
import requests

# Load environment variables
load_dotenv()

# Configure the Gemini client
try:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except TypeError:
    st.error("Error: GOOGLE_API_KEY not found. Make sure it's set in your .env file.")
    st.stop()

# Tool definitions (same as in agent.py)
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

# System prompt (same as in agent.py)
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

# Configure generation to output JSON
generation_config = {
    "response_mime_type": "application/json",
}

# Initialize the model with the system prompt
model = genai.GenerativeModel(
    model_name="gemini-2.5-pro",
    system_instruction=SYSTEM_PROMPT
)

# Streamlit UI
def main():
    st.set_page_config(
        page_title="Weather AI Agent",
        page_icon="🌤️",
        layout="wide"
    )
    
    st.title("🌤️ Weather AI Agent")
    st.markdown("Ask me anything! I can help with weather information, math problems, and more using AI reasoning.")
    
    # Initialize session state
    if "message_history" not in st.session_state:
        st.session_state.message_history = []
    if "conversation" not in st.session_state:
        st.session_state.conversation = []
    
    # Sidebar with information
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown("""
        This AI agent uses Google's Gemini model with chain-of-thought reasoning.
        
        **Available Tools:**
        - 🌤️ Weather information
        - 💻 System commands
        - 🧮 Math calculations
        - 📝 General assistance
        """)
        
        if st.button("🗑️ Clear Conversation"):
            st.session_state.message_history = []
            st.session_state.conversation = []
            st.rerun()
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        user_input = st.text_input(
            "Ask me anything:",
            placeholder="e.g., What's the weather in New York?",
            key="user_input"
        )
    
    with col2:
        send_button = st.button("Send", type="primary", use_container_width=True)
    
    # Process user input
    if send_button and user_input:
        process_user_input(user_input)
        st.rerun()
    
    # Display conversation
    display_conversation()

def process_user_input(user_query):
    """Process user input using the AI agent"""
    
    # Add user message to conversation
    st.session_state.conversation.append({
        "role": "user",
        "content": user_query
    })
    
    # Add user's query to message history for the model
    st.session_state.message_history.append({"role": "user", "parts": [user_query]})
    
    # Create a placeholder for the AI response
    with st.spinner("🤖 Thinking..."):
        # Process the query using the agent logic
        response_content = process_agent_query()
        
        # Add AI response to conversation
        st.session_state.conversation.append({
            "role": "assistant",
            "content": response_content
        })

def process_agent_query():
    """Process the agent query using the same logic as agent.py"""
    
    response_parts = []
    
    # Inner CoT Loop - same as in agent.py
    while True:
        try:
            # Send the entire history to the model
            response = model.generate_content(
                st.session_state.message_history,
                generation_config=generation_config
            )
            
            raw_result = response.text
            
            # Debug: Print what the model is returning
            print(f"DEBUG: Model returned: {raw_result}")
            
            # Add the model's raw JSON response to history
            st.session_state.message_history.append({"role": "model", "parts": [raw_result]})
            
            # Parse the JSON response
            try:
                parsed_result = json.loads(raw_result)
                # Handle case where the model returns a list instead of a dict
                if isinstance(parsed_result, list):
                    if len(parsed_result) > 0:
                        parsed_result = parsed_result[0]  # Take the first item
                    else:
                        continue  # Skip empty lists
                
                if not isinstance(parsed_result, dict):
                    continue  # Skip if not a dictionary
                    
                step = parsed_result.get("step")
            except (json.JSONDecodeError, AttributeError) as e:
                response_parts.append(f"❌ Error parsing response: {e}")
                continue
            
            if step == "TOOL":
                tool_to_call = parsed_result.get("tool")
                tool_input = parsed_result.get("input")
                
                # Add tool call to response parts
                response_parts.append(f"🛠️ **Using tool:** {tool_to_call}({tool_input})")
                
                if tool_to_call in available_tools:
                    # Execute the tool
                    tool_response = available_tools[tool_to_call](tool_input)
                    response_parts.append(f"🛠️ **Result:** {tool_response}")
                    
                    # Create the "OBSERVE" message
                    observe_message = json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_to_call,
                        "input": tool_input,
                        "output": str(tool_response)
                    })
                    
                    # Add the observation to history as a 'user' message
                    st.session_state.message_history.append({"role": "user", "parts": [observe_message]})
                else:
                    error_msg = f"Error: Tool '{tool_to_call}' not found."
                    response_parts.append(f"❌ {error_msg}")
                    
                    # Add an error message to history
                    error_message = json.dumps({
                        "step": "OBSERVE",
                        "tool": tool_to_call,
                        "input": tool_input,
                        "output": error_msg
                    })
                    st.session_state.message_history.append({"role": "user", "parts": [error_message]})
                
                continue  # Go to the next iteration of the inner loop
            
            elif step == "PLAN":
                response_parts.append(f"🧠 **Planning:** {parsed_result.get('content')}")
                continue  # Go to the next iteration of the inner loop
            
            elif step == "OUTPUT":
                response_parts.append(f"🤖 **Answer:** {parsed_result.get('content')}")
                break  # Exit the inner loop
            
            elif step == "START":
                # Handle START step - just continue without displaying anything
                continue  # Continue planning
            
            else:
                # Handle unexpected steps - don't display them to avoid clutter
                continue  # Continue planning
        
        except json.JSONDecodeError:
            error_msg = f"Error: Model returned invalid JSON: {raw_result}"
            response_parts.append(f"❌ {error_msg}")
            
            # Add an error message to the history to try and recover
            st.session_state.message_history.append({
                "role": "user", 
                "parts": ["Your last response was not valid JSON. Please correct it and follow the JSON format."]
            })
            continue  # Try again
        
        except Exception as e:
            error_msg = f"An unexpected error occurred: {e}"
            response_parts.append(f"❌ {error_msg}")
            print(f"DEBUG: Error details: {e}")
            print(f"DEBUG: Raw result was: {raw_result}")
            break  # Exit inner loop on critical error
    
    return "\n\n".join(response_parts)

def display_conversation():
    """Display the conversation history"""
    
    if not st.session_state.conversation:
        st.info("👋 Hi! I'm your AI assistant. Ask me anything - I can help with weather, math, or general questions!")
        return
    
    for message in st.session_state.conversation:
        if message["role"] == "user":
            with st.chat_message("user"):
                st.write(message["content"])
        else:
            with st.chat_message("assistant"):
                st.markdown(message["content"])

if __name__ == "__main__":
    main()
