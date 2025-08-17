# import os
# from elevenlabs.client import ElevenLabs
# from dotenv import load_dotenv
# from pathlib import Path

# # Load the API key from the .env file
# load_dotenv()
# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# def transcribe_audio(file_path: Path):
#     """
#     Transcribes an audio file using the ElevenLabs Speech-to-Text API.

#     Args:
#         file_path (Path): The Path object to the audio file.
#     """
#     if not ELEVENLABS_API_KEY:
#         print("Error: ELEVENLABS_API_KEY not found in .env file.")
#         return

#     client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

#     if not file_path.exists():
#         print(f"Error: Audio file not found at {file_path}")
#         return

#     print("Transcribing audio...")

#     try:
#         with open(file_path, "rb") as audio_file:
#             transcription = client.speech_to_text.convert(
#                 file=audio_file,
#                 model_id="scribe_v1_experimental",
#             )
        
#         print("Transcription:")
#         print(transcription.text)
    
#     except Exception as e:
#         print(f"An error occurred: {e}")

# if __name__ == "__main__":
#     # Define the audio file path
#     audio_file_path = Path("./output_gujarati.wav")

#     # Call the main function
#     transcribe_audio(audio_file_path)


import os
import logging
from google.cloud import speech
from dotenv import load_dotenv
from pathlib import Path
from typing import Optional, Dict

# Set up logging for the stt module
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

# Initialize the Google Cloud Speech-to-Text client
try:
    client = speech.SpeechClient()
except Exception as e:
    logger.error(f"Failed to initialize Google Cloud Speech-to-Text client: {e}", exc_info=True)
    client = None

async def transcribe_audio_file(file_path: Path, language_hint: Optional[str] = None) -> Optional[Dict[str, str]]:
    """
    Transcribes the given audio file using Google Cloud Speech-to-Text.

    Args:
        file_path (Path): The path to the audio file.
        language_hint (Optional[str]): A specific language code to use (e.g., 'hi-IN').

    Returns:
        Optional[Dict[str, str]]: A dictionary with the transcribed text and
                                   the language code, or None if an error occurs.
    """
    if not client:
        logger.error("Google Cloud client is not initialized.")
        return None

    if not file_path.exists():
        logger.error(f"Error: Audio file not found at {file_path}")
        return None

    logger.info("Transcribing audio...")
    
    with open(file_path, "rb") as audio_file:
        content = audio_file.read()

    audio = speech.RecognitionAudio(content=content)
    
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=16000,
        language_code=language_hint if language_hint else "en-US",
    )

    try:
        response = client.recognize(config=config, audio=audio)
        
        if not response.results:
            logger.info("Transcription returned no results.")
            return {"text": "", "language": "unknown"}

        # The API returns a full response. We'll take the best alternative.
        transcript = response.results[0].alternatives[0].transcript
        detected_language_code = response.results[0].language_code

        logger.info(f"Transcription successful. Detected language: {detected_language_code}")
        
        return {
            "text": transcript,
            "language": detected_language_code
        }

    except Exception as e:
        logger.error(f"An error occurred during transcription: {e}", exc_info=True)
        return None

# --- Main execution for demonstration ---
if __name__ == "__main__":
    # Example 1: Transcribe a Hindi audio file with a Hindi language hint
    print("--- Testing with Hindi audio and 'hi-IN' language code ---")
    audio_file_path = Path("./output_telugu.wav")
    
    if audio_file_path.exists():
        result = transcribe_audio_file(audio_file_path, language_hint='hi-IN')
        if result:
            print(f"Detected Language: {result['language']}")
            print(f"Transcribed Text: {result['text']}")
        else:
            print("Transcription failed.")
    else:
        print(f"Test audio file not found at {audio_file_path}.")
        
    print("\n" + "="*50 + "\n")