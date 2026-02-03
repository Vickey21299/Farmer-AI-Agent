import json
import uvicorn
import os
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import Response
from twilio.twiml.voice_response import VoiceResponse, Gather, Say, Redirect
from services.twilio_service import make_outbound_call
from services.gemini_response import get_gemini_response
from services.tools.weather import get_weather_info_by_city
from services.nlu import analyze_query_with_gemini
from services.nlu import NluResult
import logging

app = FastAPI()

# --- FIX: Configure the logging system at the very beginning ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Set up the logger for this module
logger = logging.getLogger(__name__)

def get_welcome_twiml(gather_url: str) -> str:
    """
    Generates TwiML for the initial welcome message and to start gathering input.
    """
    # Use your existing logic
    response = VoiceResponse()
    # The <Gather> verb listens for user input. It must wrap the <Say> verb.
    gather = Gather(
        input='speech',
        language='hi-IN',
        action=gather_url,  # The URL Twilio sends the speech to
        actionOnEmptyResult=True,
        timeout=5
    )
    gather.say(
        "नमस्ते! मैं आपका एआई किसान सहायक हूँ। कृपया अपना प्रश्न पूछें।",
        language='hi-IN'
    )
    response.append(gather)
    # If the user doesn't say anything, Twilio will redirect to this URL again
    response.redirect(url=gather_url, method='POST')
    return str(response)

def get_response_twiml(text_to_speak: str, next_url: str) -> str:
    """
    Generates TwiML to speak a message and redirect to the next turn.
    """
    response = VoiceResponse()
    response.say(
        text_to_speak,
        language='hi-IN'
    )
    # The <Redirect> verb keeps the conversation alive by sending the call back to the webhook
    response.redirect(url=next_url, method='POST')
    return str(response)

# Placeholder for a simulated data retrieval tool
def get_retrieved_data(nlu_result: dict):
    """
    Uses NLU result to call a real data retrieval function.
    """
    intent = nlu_result.get("intent")
    entities = nlu_result.get("entities", [])
    
    additional_data = {}

    if intent == "weather_forecast":
        location = next((e['value'] for e in entities if e['type'] == 'location'), "लखनऊ")
        weather_info = get_weather_info_by_city(location)
        if weather_info:
            additional_data["weather_data"] = weather_info

    # You would add similar logic for other intents
    # elif intent == "market_price_query":
    #      # ... call get_market_price_data()
    
    return additional_data

# The core /check endpoint
@app.post("/check")
async def check_nlu_and_rag_response(text_query: str = Form(...)):
    """
    An endpoint to check the NLU -> RAG -> Gemini response flow via text.
    """
    try:
        logger.info(f"Received query for /check endpoint: '{text_query}'")
        
        # Step 1: Get NLU result from the query
        logger.info("Step 1: Analyzing query with NLU model...")
        nlu_result = await analyze_query_with_gemini(user_query=text_query)

        if not nlu_result:
            logger.error("NLU analysis failed. Returning error.")
            return {"status": "error", "message": "NLU analysis failed."}
        
        logger.info(f"NLU analysis successful. Intent: {nlu_result.intent}, Entities: {nlu_result.entities}")
        
        # Step 2: Retrieve data based on the NLU result
        logger.info("Step 2: Retrieving data based on NLU result...")
        retrieved_data = get_retrieved_data(nlu_result.dict())
        logger.info(f"Data retrieved: {json.dumps(retrieved_data)}")
        
        # Step 3: Get the final response from Gemini with the retrieved data
        logger.info("Step 3: Generating final response with Gemini...")
        final_response = await get_gemini_response(
            user_query=text_query,
            additional_data=retrieved_data
        )

        if not final_response:
            logger.error("Gemini response failed. Returning error.")
            return {"status": "error", "message": "Gemini response failed."}
        
        logger.info("Final response generated successfully.")
        
        return {
            "status": "success",
            "message": "NLU, RAG, and Gemini response successful.",
            "nlu_result": nlu_result.dict(),
            "retrieved_data": retrieved_data,
            "final_response": final_response,
        }
    except Exception as e:
        logger.error(f"An error occurred in /check endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")


@app.post("/voice")
async def handle_voice_webhook(request: Request, SpeechResult: str = Form(None)):
    """
    This webhook handles the entire conversational flow.
    It's the target for both the initial call and subsequent redirects.
    """
    # Dynamic Host detection for Vercel
    vercel_url = os.getenv("VERCEL_URL")
    if vercel_url:
        host_url = f"https://{vercel_url}"
    else:
        host_url = os.getenv("NGROK_URL", f"https://{request.url.hostname}")
    
    # The URL to redirect to for the next turn
    next_url = f"{host_url}/voice"

    # If SpeechResult is present, it means the user has spoken.
    if SpeechResult:
        user_query = SpeechResult
        
        # Get the response from Gemini
        gemini_response = await get_gemini_response(user_query=user_query)
        
        if gemini_response:
            twiml = get_response_twiml(gemini_response, next_url)
            return Response(twiml, media_type="application/xml")
        else:
            # Handle the case where Gemini returns None
            error_message = "क्षमा करें, मैं इस समय आपकी सहायता नहीं कर सकता। कृपया फिर से प्रयास करें।"
            twiml = get_response_twiml(error_message, next_url)
            return Response(twiml, media_type="application/xml")
    
    # If SpeechResult is None, it's either the first call or a silence.
    # Return the welcome message TwiML to start listening.
    twiml = get_welcome_twiml(next_url)
    return Response(twiml, media_type="application/xml")

@app.post("/make_call")
async def start_outbound_call(request: Request, to_number: str = Form(...)):
    """
    An endpoint to initiate an outbound call to a given number.
    This is what you call from /docs.
    """
    # Dynamic Host detection for Vercel
    vercel_url = os.getenv("VERCEL_URL")
    if vercel_url:
        host_url = f"https://{vercel_url}"
    else:
        host_url = os.getenv("NGROK_URL", f"https://{request.url.hostname}")

    # The webhook URL Twilio will hit to start the conversation
    webhook_url = f"{host_url}/voice"

    # Use your service function to make the call
    call_result = make_outbound_call(to_number=to_number, webhook_url=webhook_url)

    if call_result.get("status") == "success":
        return {"status": "success", "message": f"Call initiated to {to_number}", "sid": call_result.get("sid")}
    else:
        raise HTTPException(status_code=500, detail=call_result.get("message"))

if __name__ == "__main__":
    # Local dev helpers
    local_url = os.getenv("VERCEL_URL", "http://127.0.0.1:5000")
    print(f"FastAPI app is running and listening for webhooks at {local_url}/voice.")
    print("Go to http://127.0.0.1:5000/docs to use the /make_call endpoint.")
    
    uvicorn.run(app, host="0.0.0.0", port=5000)
