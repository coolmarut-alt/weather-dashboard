from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from django.db import IntegrityError
from .forms import CitySearchForm
from .services import WeatherService
import requests

from .models import City
from django.utils import timezone

class HomePageTests(TestCase):
    """Tests for the home page view"""
    
    def setUp(self):
        """Set up test client - runs before each test"""
        self.client = Client()
        self.home_url = reverse('home')
    
    def test_home_page_status_code(self):
        """Test that home page returns 200 OK status"""
        response = self.client.get(self.home_url)
        self.assertEqual(response.status_code, 200)
    
    def test_home_page_uses_correct_template(self):
        """Test that home page uses the correct template"""
        response = self.client.get(self.home_url)
        self.assertTemplateUsed(response, 'weather/home.html')
        self.assertTemplateUsed(response, 'base.html')
    
    def test_home_page_contains_form(self):
        """Test that home page contains the search form"""
        response = self.client.get(self.home_url)
        self.assertContains(response, '<form')
        self.assertContains(response, 'csrf')
        self.assertIsInstance(response.context['form'], CitySearchForm)


class CitySearchFormTests(TestCase):
    """Tests for the CitySearchForm"""
    
    def test_form_valid_data(self):
        """Test form with valid city name"""
        form = CitySearchForm(data={'city': 'London'})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['city'], 'London')
    
    def test_form_empty_data(self):
        """Test form with no data"""
        form = CitySearchForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn('city', form.errors)
    
    def test_form_cleans_city_name(self):
        """Test that form converts city to title case"""
        form = CitySearchForm(data={'city': 'new york'})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['city'], 'New York')
    
    def test_form_strips_whitespace(self):
        """Test that form removes extra whitespace"""
        form = CitySearchForm(data={'city': '  London  '})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['city'], 'London')
    
    def test_form_invalid_characters(self):
        """Test form rejects invalid characters"""
        form = CitySearchForm(data={'city': 'London123'})
        self.assertFalse(form.is_valid())
        self.assertIn('city', form.errors)
    
    def test_form_renders_with_bootstrap_classes(self):
        """Test that form field has Bootstrap classes"""
        form = CitySearchForm()
        self.assertIn('form-control', form.as_p())


class WeatherServiceTests(TestCase):
    """Tests for the WeatherService"""
    
    @patch('weather.services.requests.get')
    def test_get_weather_success(self, mock_get):
        """Test successful API call"""
        # Mock API response
        mock_response = mock_get.return_value
        mock_response.json.return_value = {
            'name': 'London',
            'sys': {'country': 'GB'},
            'main': {
                'temp': 15.5,
                'feels_like': 14.2,
                'humidity': 72,
                'pressure': 1013
            },
            'weather': [{'description': 'clear sky', 'icon': '01d'}],
            'wind': {'speed': 3.5},
            'clouds': {'all': 20}
        }
        mock_response.raise_for_status.return_value = None
        
        # Call service
        result = WeatherService.get_weather('London')
        
        # Assertions
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'London')
        self.assertEqual(result['country'], 'GB')
        self.assertEqual(result['temperature'], 16)  # Rounded
        self.assertNotIn('error', result)
    
    @patch('weather.services.requests.get')
    def test_get_weather_city_not_found(self, mock_get):
        """Test API call with non-existent city"""
        mock_response = mock_get.return_value
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response=mock_response)
        
        result = WeatherService.get_weather('NonExistentCity')
        
        self.assertIn('error', result)
        self.assertIn('not found', result['error'])
    
    @patch('weather.services.requests.get')
    def test_get_weather_timeout(self, mock_get):
        """Test API call timeout"""
        mock_get.side_effect = requests.exceptions.Timeout()
        
        result = WeatherService.get_weather('London')
        
        self.assertIn('error', result)
        self.assertIn('timeout', result['error'].lower())

class CityModelTests(TestCase):
    """Tests for the City model"""
    
    def setUp(self):
        """Create test cities"""
        self.city1 = City.objects.create(
            name='London',
            country_code='GB'
        )
        self.city2 = City.objects.create(
            name='Paris',
            country_code='FR'
        )
    
    def test_city_creation(self):
        """Test creating a city"""
        self.assertEqual(self.city1.name, 'London')
        self.assertEqual(self.city1.country_code, 'GB')
        self.assertIsNotNone(self.city1.added_on)
        self.assertIsNone(self.city1.last_checked)
    
    def test_city_str_method(self):
        """Test string representation"""
        self.assertEqual(str(self.city1), 'London, GB')
        
        city_no_country = City.objects.create(name='Tokyo')
        self.assertEqual(str(city_no_country), 'Tokyo')
    
    def test_city_ordering(self):
        """Test cities are ordered by added_on (newest first)"""
        cities = City.objects.all()
        self.assertEqual(cities[0], self.city2)  # Paris (newer)
        self.assertEqual(cities[1], self.city1)  # London (older)
    
    def test_city_unique_constraint(self):
        """Test that duplicate city names are not allowed"""
        with self.assertRaises(IntegrityError):
            City.objects.create(name='London', country_code='GB')
    
    def test_city_case_insensitive_unique(self):
        """Test that city names are unique (case-insensitive)"""
        with self.assertRaises(IntegrityError):
            City.objects.create(name='london')  # Lowercase
    
    def test_update_last_checked(self):
        """Test updating last_checked timestamp"""
        self.assertIsNone(self.city1.last_checked)
        
        self.city1.update_last_checked()
        self.city1.refresh_from_db()
        
        self.assertIsNotNone(self.city1.last_checked)
        self.assertIsInstance(self.city1.last_checked, timezone.datetime)
    
    def test_get_weather_method(self):
        """Test get_weather convenience method"""
        with patch('weather.models.WeatherService.get_weather') as mock_get:
            mock_get.return_value = {'city': 'London', 'temperature': 15}
            
            result = self.city1.get_weather()
            
            self.assertEqual(result['city'], 'London')
            mock_get.assert_called_once_with('London')
    
    def test_city_count(self):
        """Test counting cities"""
        self.assertEqual(City.objects.count(), 2)
        
        City.objects.create(name='Tokyo')
        self.assertEqual(City.objects.count(), 3)
    
    def test_city_deletion(self):
        """Test deleting a city"""
        city_id = self.city1.id
        self.city1.delete()
        
        self.assertEqual(City.objects.count(), 1)
        self.assertFalse(City.objects.filter(id=city_id).exists())
    
    def test_city_validators(self):
        """Test model validators"""
        # Too short
        city = City(name='A')
        with self.assertRaises(Exception):
            city.full_clean()
        
        # Too long
        city = City(name='A' * 100)
        with self.assertRaises(Exception):
            city.full_clean()


class FavoritesViewTests(TestCase):
    """Tests for favorites functionality in views"""
    
    def setUp(self):
        self.client = Client()
        self.home_url = reverse('home')
    
    def test_add_to_favorites(self):
        """Test adding a city to favorites"""
        response = self.client.post(self.home_url, {
            'add_to_favorites': '1',
            'city_name': 'London',
            'country_code': 'GB'
        })
        
        self.assertRedirects(response, self.home_url)
        self.assertEqual(City.objects.count(), 1)
        
        city = City.objects.first()
        self.assertEqual(city.name, 'London')
        self.assertEqual(city.country_code, 'GB')
    
    def test_add_duplicate_city(self):
        """Test adding a duplicate city"""
        City.objects.create(name='London', country_code='GB')
        
        response = self.client.post(self.home_url, {
            'add_to_favorites': '1',
            'city_name': 'London',
            'country_code': 'GB'
        })
        
        # Should still only have 1 city
        self.assertEqual(City.objects.count(), 1)
    
    def test_remove_from_favorites(self):
        """Test removing a city from favorites"""
        city = City.objects.create(name='London')
        
        response = self.client.post(self.home_url, {
            'remove_from_favorites': '1',
            'city_id': city.id
        })
        
        self.assertRedirects(response, self.home_url)
        self.assertEqual(City.objects.count(), 0)
    
    @patch('weather.services.WeatherService.get_weather')
    def test_quick_search_from_favorites(self, mock_get_weather):
        """Test quick search from favorites list"""
        city = City.objects.create(name='London')
        mock_get_weather.return_value = {
            'city': 'London',
            'temperature': 15,
            'description': 'Clear'
        }
        
        response = self.client.post(self.home_url, {
            'quick_search': '1',
            'city_id': city.id
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'London')
        
        # Check that last_checked was updated
        city.refresh_from_db()
        self.assertIsNotNone(city.last_checked)
    
    def test_favorites_displayed_on_homepage(self):
        """Test that favorites are displayed"""
        # Create cities
        city1 = City.objects.create(name='London', country_code='GB')
        city2 = City.objects.create(name='Paris', country_code='FR')
        
        # Verify cities were created
        self.assertEqual(City.objects.count(), 2)
        
        response = self.client.get(self.home_url)
        
        # Check response
        self.assertEqual(response.status_code, 200)
        
        # Check context
        self.assertIn('favorite_cities', response.context)
        self.assertEqual(response.context['favorite_cities'].count(), 2)
        
        # Check content
        self.assertContains(response, 'Your Favorite Cities')
        self.assertContains(response, 'London')
        self.assertContains(response, 'Paris')
        self.assertContains(response, 'GB')
        self.assertContains(response, 'FR')
