from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError
from .forms import CitySearchForm
from .services import WeatherService
from .models import City


def home(request):
    """
    Render the homepage with weather search functionality.
    
    Handles both GET (show form) and POST (process form) requests.
    This is the standard Django form handling pattern.
    """
    weather_data = None
    form = CitySearchForm()
    
    # Get all favorite cities
    favorite_cities = City.objects.all()

    # Check if form was submitted
    if request.method == 'POST':
        form = CitySearchForm(request.POST)
        
        if 'add_to_favorites' in request.POST:
            city_name = request.POST.get('city_name')
            country_code = request.POST.get('country_code', '')
            
            try:
                # Create new city
                city = City.objects.create(
                    name=city_name,
                    country_code=country_code
                )
                messages.success(request, f'✓ {city_name} added to favorites!')
            except IntegrityError:
                # City already exists (duplicate)
                messages.warning(request, f'{city_name} is already in your favorites.')
            
            return redirect('home')

        elif 'remove_from_favorites' in request.POST:
            city_id = request.POST.get('city_id')
            city = get_object_or_404(City, id=city_id)
            city_name = city.name
            city.delete()
            messages.success(request, f'✓ {city_name} removed from favorites.')
            return redirect('home')
        
        elif 'quick_search' in request.POST:
            city_id = request.POST.get('city_id')
            city = get_object_or_404(City, id=city_id)
            
            # Get weather data
            weather_data = WeatherService.get_weather(city.name)
            
            # Update last checked timestamp
            city.update_last_checked()
            
            if weather_data and 'error' not in weather_data:
                messages.success(request, f'Weather data for {city.name} loaded!')
            elif weather_data and 'error' in weather_data:
                messages.error(request, weather_data['error'])
                weather_data = None

        # Validate form
        else:
            form = CitySearchForm(request.POST)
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
        'favorite_cities': favorite_cities,
    }
    
    return render(request, 'weather/home.html', context)