import google.generativeai as genai
from dotenv import load_dotenv
import requests
import os

# Load environment variables (make sure GOOGLE_API_KEY is in your .env file)
load_dotenv()

# Configure the Gemini client
try:
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except TypeError:
    print("Error: GOOGLE_API_KEY not found. Make sure it's set in your .env file.")
    exit()

# This function is defined but not called by main(),
# just like in your original script.
def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"
    
    return "Something went wrong"


def main():
    # Initialize the Gemini model
    # Using gemini-1.5-flash as a fast and capable equivalent to gpt-4o
    model = genai.GenerativeModel('gemini-2.5-pro')
    
    user_query = input("> ")
    
    # Send the user's query to the model
    # For a simple, non-chat prompt, just pass the string
    response = model.generate_content(user_query)

    # Print the model's text response
    print(f"🤖: {response.text}")

main()