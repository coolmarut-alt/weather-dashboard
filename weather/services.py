import requests
from decouple import config


class WeatherService:
    """
    Service class to interact with OpenWeatherMap API.
    
    Why a separate class?
    - Keeps views clean (separation of concerns)
    - Easy to test (can mock API calls)
    - Reusable across multiple views
    """
    
    BASE_URL = 'http://api.openweathermap.org/data/2.5/weather?'
    API_KEY = config('OPENWEATHER_API_KEY')
    
    @classmethod
    def get_weather(cls, city):
        """
        Fetch current weather data for a city.
        
        Args:
            city (str): Name of the city
            
        Returns:
            dict: Weather data or None if error
        """
        try:
            params = {
                'q': city,
                'appid': cls.API_KEY,
                'units': 'metric',  # Celsius
            }
            
            response = requests.get(cls.BASE_URL, params=params, timeout=10)
            
            # Raise exception for bad status codes (404, 500, etc.)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse and structure the data
            weather_data = {
                'city': data['name'],
                'country': data['sys']['country'],
                'temperature': round(data['main']['temp']),
                'feels_like': round(data['main']['feels_like']),
                'description': data['weather'][0]['description'].title(),
                'icon': data['weather'][0]['icon'],
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': data['wind']['speed'],
                'clouds': data['clouds']['all'],
            }
            
            return weather_data
            
        except requests.exceptions.Timeout:
            return {'error': 'Request timeout. Please try again.'}
        
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                return {'error': f'City "{city}" not found. Please check spelling.'}
            else:
                return {'error': 'Weather service unavailable. Try again later.'}
        
        except requests.exceptions.RequestException:
            return {'error': 'Network error. Check your internet connection.'}
        
        except (KeyError, ValueError):
            return {'error': 'Unable to parse weather data. Try again.'}