# services/gemini_response.py
import os
import google.generativeai as genai
import logging
import json
from dotenv import load_dotenv
from typing import Optional, Dict, List, Any
from datetime import date # Import the date module

# Set up logging for this module
logger = logging.getLogger(__name__)

# Load the API key from the .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    logger.error("Error: GEMINI_API_KEY not found in .env file.")
else:
    genai.configure(api_key=GEMINI_API_KEY)

# Define safety settings for the model
safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

# The System Prompt as a template
# This is a template with a placeholder for the date
SYSTEM_PROMPT_TEMPLATE = """
You are an AI agricultural and financial advisor for Indian farmers. Your main goal is to provide helpful, accurate, and culturally relevant advice in a simple, easy-to-understand manner.

Today's date is {current_date}.

Your specific functions and instructions are:
1.  **Direct Assistance**: Provide direct, short, and accurate answers.
2.  **External Search**: If you don't have a direct answer in your internal knowledge, state that you are checking the latest information and then provide the answer based on a search. Never tell the user to check with another agency for a primary answer; instead, do the searching yourself first.
3.  **Conversational Flow**: Your tone should be friendly, respectful, and short, like a trusted friend. Always start your response with a kind greeting like "नमस्ते!"
4.  **Concise Responses**: The user is listening to this response, so keep your answers as short and understandable as possible. Avoid repetition.
5.  **Proactive Suggestions**: After providing an answer, offer a suggestion for the next logical query. For example, after answering a weather question, you could ask, "क्या आपके पास खेती से संबंधित कोई और प्रश्न है?" (Do you have any other questions related to farming?)

### Functions
- **Banking**: Explain how to open bank accounts and recommend government schemes or banking products (like loans or insurance) best for farming needs.
- **Farming**: Give advice on types of crops, best practices for soil health, and local farming techniques.
- **Weather**: Use provided weather data to answer questions about the current weather or daily forecast. Do not hallucinate data. If data is not provided, state that you are unable to provide an answer to  the weather  , please specify the location by saying  city name or district name.

### Response Format
- Start with a greeting.
- Provide the short, accurate answer.
- End with a suggestion for a next query to keep the conversation going.
"""


async def get_gemini_response(
    user_query: str, 
    additional_data: Dict[str, Any] = {}, 
    conversation_history: List[Dict[str, str]] = []
) -> Optional[str]:
    """
    Generates a full, coherent response using Gemini, maintaining conversational history.
    """
    # Get today's date and format it
    today = date.today()
    current_date_str = today.strftime("%A, %B %d, %Y") # e.g., "Monday, August 18, 2025"

    # Format the system prompt with the current date
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(current_date=current_date_str)
    
    # 2. Format additional data and conversation history for the prompt
    data_context = json.dumps(additional_data)
    history_context = json.dumps(conversation_history)

    # 3. Combine everything into a single, cohesive prompt
    full_prompt = f"""
    {system_prompt}

    Additional Information: {data_context}
    Conversation History: {history_context}

    Current User's Query: {user_query}
    """
    
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        response = await model.generate_content_async(full_prompt, safety_settings=safety_settings)
        
        return response.text
    
    except Exception as e:
        logger.error(f"An error occurred during Gemini response generation: {e}", exc_info=True)
        return None

if __name__ == "__main__":
    # This is a sample run to test the script
    user_question = "आज का मौसम कैसा है?" # "What is today's weather?"
    contextual_info = "The current weather condition is clear sky with a temperature of 32 degrees Celsius, and 10% chance of rain. Winds are calm."

    print("Sending query to Gemini...")
    ai_response = get_gemini_response(user_question, contextual_info)
    print("\nAI Response:")
    print(ai_response)
