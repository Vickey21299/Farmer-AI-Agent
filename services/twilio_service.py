import os
import logging
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
from dotenv import load_dotenv

# Set up logging for the twilio_service module
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Initialize the Twilio Client
if not all([TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER]):
    logger.error("Error: Twilio credentials or phone number not found in .env file.")
    client = None
else:
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def make_outbound_call(to_number: str, webhook_url: str):
    """
    Initiates an outbound phone call that connects to a specified webhook URL.
    
    Args:
        to_number (str): The phone number to call in E.164 format.
        webhook_url (str): The URL that Twilio will request for call instructions.
    """
    if not client:
        logger.error("Twilio client is not initialized. Check your environment variables.")
        return {"status": "error", "message": "Twilio client not initialized."}
    
    try:
        call = client.calls.create(
            to=to_number,
            from_=TWILIO_PHONE_NUMBER,
            url=webhook_url
        )
        logger.info(f"Outbound call initiated to {to_number}. SID: {call.sid}")
        return {"status": "success", "sid": call.sid}

    except Exception as e:
        logger.error(f"Failed to make Twilio call: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
        

def get_welcome_twiml(gather_url: str) -> str:
    """
    Generates TwiML for the initial welcome message and to start gathering input.
    """
    response = VoiceResponse()
    gather = Gather(
        input='speech',
        language='hi-IN', # Use Hindi for speech recognition
        action=gather_url
    )
    gather.say(
        "नमस्ते, किसान। मैं आपकी सहायता के लिए यहाँ हूँ। कृपया अपना प्रश्न पूछें।",
        language='hi-IN' # Use Hindi voice
    )
    response.append(gather)
    # If the user doesn't say anything, repeat the welcome message
    response.say("मुझे आपका प्रश्न नहीं मिला। कृपया फिर से प्रयास करें।", language='hi-IN')
    response.redirect(gather_url)
    return str(response)

def get_response_twiml(gemini_response: str) -> str:
    """
    Generates TwiML to speak the Gemini response and hang up.
    """
    response = VoiceResponse()
    response.say(
        gemini_response,
        language='hi-IN' # Use Hindi voice
    )
    # After speaking the response, we can hang up the call for this simple example.
    # For a continued conversation, you would use a <Redirect> or another <Gather>.
    response.hangup()
    return str(response)