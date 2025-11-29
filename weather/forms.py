from django import forms


class CitySearchForm(forms.Form):
    """
    Form for searching weather by city name.
    
    This form uses Django's built-in Form class (not ModelForm)
    because we're not saving data to database yet - just searching.
    """
    
    city = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Enter city name (e.g., London, New York)',
            'aria-label': 'City name',
        }),
        label='City Name',
        help_text='Enter any city name to get current weather',
    )
    
    def clean_city(self):
        """
        Custom validation for city field.
        
        This method is automatically called by Django when form.is_valid() runs.
        Method name pattern: clean_<field_name>
        """
        city = self.cleaned_data.get('city')
        
        # Remove extra whitespace
        city = city.strip()
        
        # Check if city contains only valid characters
        if not city.replace(' ', '').replace('-', '').isalpha():
            raise forms.ValidationError(
                'City name should only contain letters, spaces, and hyphens.'
            )
        
        # Convert to title case (London, New York)
        city = city.title()
        
        return city