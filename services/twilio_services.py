# services/twilio_service.py
import os
import logging
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Say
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
        return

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

# The original generate_twiml and make_call_and_speak functions can remain for other purposes
def generate_twiml(text_to_speak: str, language: str = 'en-US', voice: str = 'alice') -> str:
    # ... (the rest of the original function) ...
    response = VoiceResponse()
    response.say(text_to_speak, language=language, voice=voice)
    return str(response)

# Example:
if __name__ == "__main__":
    my_phone_number = "+919315222516" # Replace with your number
    # This URL should be the /call endpoint of your FastAPI app
    webhook_url = "https://your-ngrok-url.ngrok-free.app/call"

    print("Attempting to make an outbound call...")
    make_outbound_call(my_phone_number, webhook_url)