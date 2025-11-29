from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from .forms import CitySearchForm
from .services import WeatherService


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


# Import requests for the mock
import requests