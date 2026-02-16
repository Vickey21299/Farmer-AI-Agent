# services/gemini_api.py

import os
import google.generativeai as genai
import logging
from dotenv import load_dotenv
from typing import Optional

# Set up logging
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

async def get_llm_response(full_prompt: str, is_json: bool = False) -> Optional[str]:
    """
    Asynchronously calls the Gemini API with a prepared prompt.

    Args:
        full_prompt (str): The complete prompt, including system instructions, history, and user query.
        is_json (bool): If True, requests the model to return a JSON object.

    Returns:
        Optional[str]: The response text, or None if an error occurs.
    """
    if not GEMINI_API_KEY:
        return None
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        config = {"temperature": 0.1}
        if is_json:
            config["response_mime_type"] = "application/json"
        
        response = await model.generate_content_async(full_prompt, generation_config=config, safety_settings=safety_settings)
        return response.text
    except Exception as e:
        logger.error(f"An error occurred during LLM call: {e}", exc_info=True)
        return None
