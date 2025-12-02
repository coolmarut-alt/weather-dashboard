from django.contrib import admin
from .models import City


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    """
    Admin interface for City model.
    
    Provides a nice interface to manage cities without writing views.
    Great for testing and content management!
    """
    
    list_display = ['name', 'country_code', 'added_on', 'last_checked']
    list_filter = ['country_code', 'added_on']
    search_fields = ['name', 'country_code']
    readonly_fields = ['added_on', 'last_checked']
    ordering = ['-added_on']
    
    # Customize how fields are displayed
    fieldsets = (
        ('City Information', {
            'fields': ('name', 'country_code')
        }),
        ('Metadata', {
            'fields': ('added_on', 'last_checked'),
            'classes': ('collapse',)  # Collapsible section
        }),
    )
    
    # Add actions
    actions = ['check_weather']
    
    def check_weather(self, request, queryset):
        """Admin action to check weather for selected cities"""
        for city in queryset:
            city.update_last_checked()
        self.message_user(request, f"Updated last_checked for {queryset.count()} cities.")
    check_weather.short_description = "Update last checked timestamp"

