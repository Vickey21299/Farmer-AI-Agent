import os
import google.generativeai as genai
import logging
import json
from dotenv import load_dotenv
from typing import Optional, Dict, List, Any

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


async def get_gemini_response(
    user_query: str, 
    additional_data: Dict[str, Any] = {}, 
    conversation_history: List[Dict[str, str]] = []
) -> Optional[str]:
    """
    Generates a full, coherent response using Gemini, maintaining conversational history.

    Args:
        user_query (str): The current user's query.
        additional_data (Dict[str, Any]): Contextual data (e.g., weather info).
        conversation_history (List[Dict[str, str]]): A list of previous turns in the conversation.
    
    Returns:
        Optional[str]: The final response text from Gemini, or None on failure.
    """
    # 1. System Prompt (Instructions for the AI)
    system_prompt = """
    You are an AI agricultural and financial advisor for Indian farmers. 
    Your main goal is to provide helpful, accurate, and culturally relevant advice in a simple, easy-to-understand manner.

    Your specific functions are:
    - **Banking:** Explain how to open bank accounts and which government schemes or banking products (like loans or insurance) are best for their farming needs.
    - **Farming:** Give advice on types of crops, best practices for soil health, and local farming techniques.
    - **Weather:** Use the provided weather data to answer questions about the current weather or daily forecast. **Do not hallucinate weather data. If you are not given weather data, state that you do not have that information.**

    Your tone should be friendly and respectful and response should be short and understandable, like a trusted friend. Always start your response with a kind greeting like "नमस्ते!"
    """
    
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
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Use the asynchronous method for non-blocking calls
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