from django.test import TestCase, Client
from django.urls import reverse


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
    
    def test_home_page_contains_title(self):
        """Test that home page contains expected title"""
        response = self.client.get(self.home_url)
        self.assertContains(response, 'Welcome to Weather Dashboard')
    
    def test_home_page_contains_features(self):
        """Test that home page shows feature cards"""
        response = self.client.get(self.home_url)
        self.assertContains(response, 'Search Weather')
        self.assertContains(response, 'Save Favorites')
        self.assertContains(response, '5-Day Forecast')
    
    def test_home_url_resolves_to_home_view(self):
        """Test that the URL name 'home' resolves correctly"""
        from weather.views import home
        from django.urls import resolve
        
        view = resolve(self.home_url)
        self.assertEqual(view.func, home)