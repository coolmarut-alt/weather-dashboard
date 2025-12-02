from django.db import models
from django.core.validators import MinLengthValidator, MaxLengthValidator
from django.utils import timezone


class City(models.Model):
    """
    Model to store favorite cities for quick weather lookup.
    
    Why use a model?
    - Persistent storage (data survives server restart)
    - Built-in validation
    - Easy querying with Django ORM
    - Admin interface integration
    """
    
    name = models.CharField(
        max_length=85,
        validators=[
            MinLengthValidator(2, 'City name must be at least 2 characters.'),
            MaxLengthValidator(85, 'City name is too long.')
        ],
        help_text='City name (e.g., London, New York)'
    )
    
    country_code = models.CharField(
        max_length=2,
        blank=True,
        help_text='Two-letter country code (e.g., GB, US)'
    )
    
    # Metadata
    added_on = models.DateTimeField(
        auto_now_add=True,
        help_text='When the city was added to favorites'
    )
    
    last_checked = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last time weather was checked for this city'
    )
    
    # For future: link to users (in Step 6 we might add authentication)
    # user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        verbose_name = 'City'
        verbose_name_plural = 'Cities'
        ordering = ['-added_on']  # Newest first
        # Prevent duplicate city names (case-insensitive)
        constraints = [
            models.UniqueConstraint(
                models.functions.Lower('name'),
                name='unique_city_name'
            )
        ]
    
    def __str__(self):
        """String representation of the model"""
        if self.country_code:
            return f"{self.name}, {self.country_code}"
        return self.name
    
    def update_last_checked(self):
        """Update the last_checked timestamp"""
        self.last_checked = timezone.now()
        self.save(update_fields=['last_checked'])
    
    def get_weather(self):
        """
        Get weather data for this city.
        Convenience method to fetch weather directly from model instance.
        """
        from .services import WeatherService
        return WeatherService.get_weather(self.name)
