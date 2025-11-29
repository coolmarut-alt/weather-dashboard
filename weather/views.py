from django.shortcuts import render


def home(request):
    """
    Render the homepage.
    
    This is a simple function-based view that renders the home template.
    In future steps, we'll add weather search functionality here.
    """
    context = {
        'page_title': 'Home',
    }
    return render(request, 'weather/home.html', context)