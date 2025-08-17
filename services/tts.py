import os
import wave
from elevenlabs import ElevenLabs, VoiceSettings
from dotenv import load_dotenv
from pathlib import Path

# Load the API key from the .env file
load_dotenv()
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

def text_to_speech(text_to_speak: str, output_path: Path, stability: float = 0.5):
    """
    Converts text to an audio file using the ElevenLabs Text-to-Speech API
    with adjustable voice settings.

    Args:
        text_to_speak (str): The text to be converted to speech.
        output_path (Path): The Path object for the output WAV file.
        stability (float): The stability of the voice (0.0 to 1.0).
                           Lower values can lead to a more varied and faster pace.
    """
    if not ELEVENLABS_API_KEY:
        print("Error: ELEVENLABS_API_KEY not found in .env file.")
        return

    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    
    print(f"Generating audio for: '{text_to_speak}'...")

    try:
        # Create a VoiceSettings object to control the voice's characteristics
        voice_settings = VoiceSettings(
            stability=stability,
            similarity_boost=0.75, # Keeping this value consistent for better results
        )

        audio_stream = client.text_to_speech.convert(
            text=text_to_speak,
            voice_id="MF4J4IDTRo0AxOO4dpFR",
            model_id="eleven_multilingual_v2",
            output_format="pcm_16000",
            voice_settings=voice_settings # Pass the new settings here
        )
        
        with wave.open(str(output_path), 'wb') as wav_file:
            wav_file.setnchannels(1) 
            wav_file.setsampwidth(2)
            wav_file.setframerate(16000)
            
            for chunk in audio_stream:
                if chunk:
                    wav_file.writeframes(chunk)
        
        print(f"Audio saved to {output_path}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Define a list of test cases in different languages
    test_cases = {
        "Hindi": "गेहूं में लगने वाले कीड़े से कैसे बचें?",
    }

    # Loop through each test case and generate an audio file
    for lang, text in test_cases.items():
        output_file = Path(f"./output_{lang}.wav")
        text_to_speech(text, output_file)
        print("-" * 20)