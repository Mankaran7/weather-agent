# Weather AI Agent with Streamlit Frontend

A conversational AI agent powered by Google's Gemini model with a beautiful Streamlit web interface. The agent can help with weather information, math problems, system commands, and general assistance using chain-of-thought reasoning.

## Features

- 🌤️ **Weather Information**: Get real-time weather data for any city
- 🧮 **Math Calculations**: Solve mathematical problems step by step
- 💻 **System Commands**: Execute system commands (use with caution)
- 📝 **General Assistance**: Ask questions and get AI-powered responses
- 🎨 **Beautiful UI**: Modern, responsive Streamlit interface
- 🧠 **Chain of Thought**: AI shows its reasoning process

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Environment Variables**:
   Create a `.env` file in the project root and add your Google API key:
   ```
   GOOGLE_API_KEY=your_google_api_key_here
   ```

3. **Run the Streamlit App**:
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Open in Browser**:
   The app will automatically open in your default browser at `http://localhost:8501`

## Usage

1. **Ask Questions**: Type your question in the input field
2. **Weather Queries**: Try "What's the weather in New York?"
3. **Math Problems**: Try "Solve 2 + 3 * 5 / 10"
4. **General Questions**: Ask anything you'd like help with

## Files

- `streamlit_app.py`: Main Streamlit application
- `agent.py`: Original command-line agent
- `main.py`: Simple Gemini model example
- `requirements.txt`: Python dependencies
- `.env`: Environment variables (create this file)

## Notes

- The agent uses Google's Gemini 2.5 Pro model
- Weather data is fetched from wttr.in
- System commands are executed on your local machine (use carefully)
- The AI shows its reasoning process for transparency
