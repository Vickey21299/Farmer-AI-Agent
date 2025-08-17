import requests
import os
import logging
from typing import Optional, Dict
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()
# Load the API key from the environment variable
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

def get_coordinates(city_name: str, country_code: str = "IN") -> Optional[Dict]:
    """
    Converts a city name to geographical coordinates (latitude and longitude)
    using the OpenWeatherMap Geocoding API.
    
    Args:
        city_name (str): The name of the city.
        country_code (str): The two-letter country code (defaulting to 'IN' for India).

    Returns:
        Optional[Dict]: A dictionary with 'lat', 'lon', and 'name' if successful, otherwise None.
    """
    if not OPENWEATHER_API_KEY:
        logger.error("Error: OPENWEATHER_API_KEY not found in .env file.")
        return None
    
    # API endpoint for geocoding
    # We use only the city name and country code for better reliability outside the US
    url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name},{country_code}&limit=1&appid={OPENWEATHER_API_KEY}"
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status() # Raise an exception for bad status codes
        data = response.json()
        
        if data:
            # The API returns a list; we take the first result.
            location = data[0]
            logger.info(f"Geocoding successful for {city_name}. Coordinates: Lat={location.get('lat')}, Lon={location.get('lon')}")
            return {
                "lat": location.get("lat"),
                "lon": location.get("lon"),
                "name": location.get("name"),
            }
        else:
            logger.warning(f"Could not find coordinates for location: {city_name}, {country_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Geocoding API failed: {e}", exc_info=True)
        return None
    except Exception as e:
        logger.error(f"An unexpected error occurred during geocoding: {e}", exc_info=True)
        return None

if __name__ == "__main__":
    # Example usage for testing
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    test_city = "pune"
    coords = get_coordinates(test_city)
    
    if coords:
        print(f"\nCoordinates for {coords['name']}:")
        print(f"Latitude: {coords['lat']}")
        print(f"Longitude: {coords['lon']}")
    else:
        print(f"Failed to get coordinates for {test_city}.")