# main.py
import asyncio
import requests
import json
import logging
import uvicorn
import aiohttp
import os
from fastapi import FastAPI, Request, Form
from twilio.twiml.voice_response import VoiceResponse, Gather, Redirect
from services.twilio_services import generate_twiml
from services.nlu import analyze_query_with_gemini
from services.gemini_response import get_gemini_response
from typing import Dict, Any
from services.tts import text_to_speech
from services.stt import transcribe_audio_file
from dotenv import load_dotenv
from pathlib import Path

# Set up logging for the main script
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# A simple dictionary to store conversation history per call session
session_history: Dict[str, Any] = {}

# --- FastAPI Application ---
app = FastAPI()

# A mapping from digit to language code
LANGUAGE_MAP = {
    '1': 'hi-IN', # Hindi
    '2': 'en-US', # English
    '3': 'ta-IN', # Tamil
    '4': 'gu-IN', # Gujarati
}

@app.post("/set-language")
async def handle_language_selection(
    caller_id: str = Form(..., alias='CallSid'),
    digits: str = Form(...)
):
    """
    Captures the user's language selection and redirects the call.
    """
    selected_language_code = LANGUAGE_MAP.get(digits)
    
    response = VoiceResponse()
    
    if selected_language_code:
        session_history[caller_id]['language'] = selected_language_code
        logger.info(f"Caller {caller_id} selected language: {selected_language_code}")
        
        # Greet the user in their chosen language
        if selected_language_code == 'hi-IN':
            response.say("नमस्ते! आप हिंदी में बात कर सकते हैं।", language="hi-IN", voice="Google.hi-IN-Wavenet-B")
        elif selected_language_code == 'en-US':
            response.say("Hello! You can now speak in English.", language="en-US", voice="Google.en-US-Wavenet-D")
        elif selected_language_code == 'ta-IN':
            response.say("வணக்கம்! நீங்கள் இப்போது தமிழில் பேசலாம்.", language="ta-IN", voice="Google.ta-IN-Wavenet-A")
        elif selected_language_code == 'gu-IN':
            response.say("નમસ્કાર! તમે હવે ગુજરાતીમાં વાત કરી શકો છો.", language="gu-IN", voice="Google.gu-IN-Wavenet-B")
            
        # The main conversation starts here with a Gather
        response.gather(
            input="speech",
            language=selected_language_code,
            action="/voice",
            speechTimeout="auto"
        )
    else:
        response.say("यह एक अमान्य चयन है।", language="hi-IN")
        response.say("That is an invalid selection.", language="en-US")
        response.redirect('/call') # Redirect back to the beginning

    return str(response)


from fastapi.responses import JSONResponse
from pathlib import Path
# HTTPException is used to raise errors in FastAPI
from fastapi import HTTPException

# Set a path to a local audio file for testing
DUMMY_AUDIO_FILE_PATH = Path("./output_hindi.wav") # This is already a Path object

# ... (rest of your FastAPI app code) ...

@app.post("/call-and-process")
async def call_and_process_pipeline(call_data: dict):
    """
    Receives a phone number and runs the full pipeline with a local audio file.

    Args:
        call_data (dict): A JSON object containing the phone number.
    """
    to_number = call_data.get('number')
    if not to_number:
        raise HTTPException(status_code=400, detail="Phone number is required.")

    if not DUMMY_AUDIO_FILE_PATH.exists():
        raise HTTPException(status_code=404, detail="Dummy audio file not found.")

    logger.info(f"Initiating pipeline for {to_number} using local audio file.")

    session_id = f"test_{to_number}"
    session_history[session_id] = {
        'history': [],
        'language': 'hi-IN' # Assumed language for the dummy test
    }

    try:
        # Step 1: Transcribe the audio using the STT service
        # Ensure you pass a Path object here
        stt_result = await transcribe_audio_file(DUMMY_AUDIO_FILE_PATH , language_hint='hi-IN')
        if not stt_result or not stt_result.get('text'):
            raise ValueError("STT failed or returned empty text.")

        user_query = stt_result['text']
        logger.info(f"STT Result: '{user_query}'")

        # Step 2: Analyze the query with NLU
        nlu_result = await analyze_query_with_gemini(user_query)
        if not nlu_result:
            raise ValueError("NLU analysis failed.")

        # Update session history
        session_history[session_id]['history'].append({'role': 'user', 'parts': user_query})

        # Step 3: Generate a response from Gemini
        response_text = await get_gemini_response(
            nlu_result,
            {}, # Dummy additional data
            json.dumps(session_history[session_id]['history'])
        )
        logger.info(f"Gemini Response: '{response_text}'")
        if not response_text:
            raise ValueError("LLM response generation failed.")

        # Step 4: Convert the response text to a .wav file with TTS
        output_path = Path(f"./audio_response_{session_id}.wav")
        text_to_speech(response_text, output_path)
        # Update session history
        session_history[session_id]['history'].append({'role': 'model', 'parts': response_text})

        logger.info("Pipeline executed successfully. You can now use Twilio to play the response.")

        return JSONResponse(status_code=200, content={"detail": f"Pipeline successful. Response saved to {output_path}"})

    except Exception as e:
        logger.error(f"An error occurred during pipeline execution: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
    

@app.post("/voice")
async def handle_voice(
    caller_id: str = Form(..., alias='CallSid'),
    transcribed_text: str = Form(..., alias='SpeechResult')
):
    """
    Handles the user's voice input, which has already been transcribed by Twilio.
    """
    if not transcribed_text:
        logger.error("Twilio returned an empty transcription.")
        return generate_twiml("क्षमा करें, मुझे आपकी बात समझ नहीं आई।", language="hi-IN", voice="Google.hi-IN-Wavenet-B")

    logger.info(f"Processing voice input for {caller_id}. Transcribed text: '{transcribed_text}'")
    
    try:
        # Get the language from the session
        session_data = session_history.get(caller_id, {})
        selected_language = session_data.get('language', 'hi-IN')
        
        # Step 1: Analyze the query with NLU
        nlu_result = await analyze_query_with_gemini(transcribed_text)

        if not nlu_result:
            raise Exception("NLU analysis failed.")
        
        # Step 2: Use NLU result to generate a final text response with Gemini
        response_text = await get_gemini_response(
            nlu_result.dict(),
            {}, # Additional data placeholder
            json.dumps(session_history[caller_id]['history'])
        )

        if not response_text:
            raise Exception("LLM response generation failed.")
        
        # Update session history with the user's turn
        session_history[caller_id]['history'].append({'role': 'user', 'parts': transcribed_text})

        # Step 3: Use Twilio to speak the response back
        response_twiml = generate_twiml(
            response_text,
            language=selected_language,
            voice='Google.hi-IN-Wavenet-B' # Voice selection based on language, you can expand this
        )
        
        # Add the Gather verb to continue the conversation
        response_twiml += '<Gather input="speech" action="/voice" language="{}" speechTimeout="auto" method="POST"/>'.format(selected_language)
        
        # Update session history with the model's turn
        session_history[caller_id]['history'].append({'role': 'model', 'parts': response_text})
        
        return response_twiml
    
    except Exception as e:
        logger.error(f"An error occurred during call processing: {e}", exc_info=True)
        fallback_message = "क्षमा करें, मैं इस समय आपकी मदद नहीं कर सकता। कृपया कुछ समय बाद पुनः प्रयास करें।"
        return generate_twiml(fallback_message, language='hi-IN', voice='Google.hi-IN-Wavenet-B')

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=5000)