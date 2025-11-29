# Weather Dashboard 🌤️

A modern weather dashboard built with Django 5 and Bootstrap 5.

## Features
- Search weather by city name
- Save favorite cities
- View 5-day forecast
- Beautiful responsive UI

## Tech Stack
- Django 5
- Bootstrap 5
- OpenWeatherMap API
- SQLite Database

## Setup Instructions

### Prerequisites
- Python 3.10 or higher
- Git

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd weather_dashboard
```

2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file and add your API key:
```
OPENWEATHER_API_KEY=your_api_key_here
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Start development server:
```bash
python manage.py runserver
```

7. Open browser: `http://127.0.0.1:8000/`

## Author
MARUT SAHA

## License
MIT License