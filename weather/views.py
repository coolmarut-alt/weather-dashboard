from django.shortcuts import render
from django.contrib import messages
from .forms import CitySearchForm
from .services import WeatherService


def home(request):
    """
    Render the homepage with weather search functionality.
    
    Handles both GET (show form) and POST (process form) requests.
    This is the standard Django form handling pattern.
    """
    weather_data = None
    form = CitySearchForm()
    
    # Check if form was submitted
    if request.method == 'POST':
        form = CitySearchForm(request.POST)
        
        # Validate form
        if form.is_valid():
            city = form.cleaned_data['city']
            
            # Get weather data from API
            weather_data = WeatherService.get_weather(city)
        
            # Check for errors
            if weather_data and 'error' in weather_data:
                messages.error(request, weather_data['error'])
                weather_data = None
            elif weather_data:
                messages.success(request, f'Weather data for {city} loaded successfully!')
    
    context = {
        'form': form,
        'weather_data': weather_data,
    }
    
    return render(request, 'weather/home.html', context)