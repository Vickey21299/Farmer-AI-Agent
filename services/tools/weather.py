# services/weather.py
import requests
import os
import logging
import json
from typing import Optional, Dict
from dotenv import load_dotenv
# Import the geocoding function from your services
from services.tools.geocoding import get_coordinates
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)
load_dotenv()
# Load the API key from the environment variable
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_weather_info_by_city(city_name: str) -> Optional[Dict]:
    """
    Retrieves weather data for a given city name by first geocoding it.
    
    Args:
        city_name (str): The name of the city.
    
    Returns:
        Optional[Dict]: A dictionary with weather information if successful, otherwise None.
    """
    if not OPENWEATHER_API_KEY:
        logger.error("Error: OPENWEATHER_API_KEY not found in .env file.")
        return None

    # Step 1: Get coordinates from the city name
    coords = get_coordinates(city_name)
    if not coords:
        logger.error(f"Failed to get coordinates for {city_name}.")
        return None

    lat = coords['lat']
    lon = coords['lon']
    
    # We will use the One Call API 3.0, as the 2.5 daily forecast is deprecated.
    # The 'cnt' parameter is not used in the One Call API.
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
    try:
        # Step 2: Call the weather API with the coordinates
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))  # For debugging purposes
        # Extract and format the necessary information
        
        logger.info(f"Successfully retrieved weather data for {city_name}.")
        return data
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Weather API call failed: {e}", exc_info=True)
        return None
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        return None

if __name__ == "__main__":
    # Example usage for testing
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    test_city = "Pune"
    print(f"Attempting to get weather information for {test_city}...")
    
    weather_data = get_weather_info_by_city(test_city)
    if weather_data:
        print(f"\nWeather data for {test_city}:")
        print(json.dumps(weather_data, indent=2, ensure_ascii=False))
    else:
        print("\nFailed to retrieve weather data. Check logs for details.")