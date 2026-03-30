from django.shortcuts import render
from django.contrib import messages
import requests
import datetime

def home(request):
    # Default city or from POST
    city = request.POST.get('city', 'indore').strip()

    # OpenWeatherMap API
    WEATHER_API_KEY = '4434a50f808a001465a166afdac2099b'
    weather_url = 'https://api.openweathermap.org/data/2.5/weather'
    weather_params = {'q': city, 'appid': WEATHER_API_KEY, 'units': 'metric'}

    # Google Custom Search (optional)
    SEARCH_ENGINE_ID = ''  # Leave empty if not using Google images
    image_url = None

    if SEARCH_ENGINE_ID:  # Only run if Search Engine ID exists
        try:
            GOOGLE_API_KEY = WEATHER_API_KEY  # Or a separate Google API key
            query = f"{city} 1920x1080"
            city_url = 'https://www.googleapis.com/customsearch/v1'
            search_params = {
                'key': GOOGLE_API_KEY,
                'cx': SEARCH_ENGINE_ID,
                'q': query,
                'searchType': 'image',
                'imgSize': 'xlarge',
                'start': 1
            }
            search_data = requests.get(city_url, params=search_params).json()
            search_items = search_data.get("items", [])
            if search_items and len(search_items) > 0:
                image_url = search_items[0].get('link')
        except Exception:
            image_url = None

    # Fallback to default image if Google search fails
    if not image_url:
        image_url = '/static/images/default_bg.jpg'  # Make sure this exists

    try:
        # Get weather data
        data = requests.get(weather_url, params=weather_params).json()
        if data.get('cod') != 200:
            raise KeyError(data.get('message', 'City not found'))

        description = data['weather'][0]['description']
        icon = data['weather'][0]['icon']
        temp = data['main']['temp']
        day = datetime.date.today()

        return render(request, 'weatherapp/index.html', {
            'description': description,
            'icon': icon,
            'temp': temp,
            'day': day,
            'city': city,
            'exception_occurred': False,
            'image_url': image_url
        })

    except KeyError:
        messages.error(request, f"Weather data for '{city}' not found. Showing default.")
        day = datetime.date.today()
        return render(request, 'weatherapp/index.html', {
            'description': 'clear sky',
            'icon': '01d',
            'temp': 25,
            'day': day,
            'city': 'indore',
            'exception_occurred': True,
            'image_url': image_url
        })