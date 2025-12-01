import requests
import json
from datetime import datetime, timedelta
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class WeatherAgent:
    def __init__(self):
        self.api_key = "demo_key"  # Use OpenWeatherMap API in production
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    def get_weather_forecast(self, destination: str, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Get weather forecast for the travel dates
        """
        try:
            # Mock weather data - in production, integrate with real weather API
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            forecast = []
            current_date = start
            while current_date <= end:
                daily_forecast = {
                    'date': current_date.strftime('%Y-%m-%d'),
                    'temperature': {'high': 72, 'low': 58, 'unit': 'F'},
                    'condition': 'Partly Cloudy',
                    'precipitation_chance': 20,
                    'humidity': 65,
                    'wind_speed': '8 mph'
                }
                forecast.append(daily_forecast)
                current_date += timedelta(days=1)
            
            considerations = self._generate_weather_considerations(forecast)
            
            return {
                'destination': destination,
                'forecast': forecast,
                'considerations': considerations,
                'best_activities': self._suggest_activities_based_on_weather(forecast)
            }
            
        except Exception as e:
            logger.error(f"Weather forecast error: {str(e)}")
            return {'forecast': [], 'considerations': []}

    def _generate_weather_considerations(self, forecast: list) -> list:
        """Generate travel considerations based on weather forecast"""
        considerations = []
        
        for day in forecast:
            if day['precipitation_chance'] > 50:
                considerations.append(f"High chance of rain on {day['date']} - pack umbrella")
            if day['temperature']['high'] > 85:
                considerations.append(f"Hot weather on {day['date']} - pack light clothing")
            if day['temperature']['low'] < 40:
                considerations.append(f"Cold weather on {day['date']} - pack warm clothing")
        
        return considerations

    def _suggest_activities_based_on_weather(self, forecast: list) -> list:
        """Suggest activities based on weather conditions"""
        suggestions = []
        
        for day in forecast:
            if day['precipitation_chance'] < 30:
                suggestions.append({
                    'date': day['date'],
                    'suggestions': ['Outdoor activities', 'Sightseeing', 'Beach day']
                })
            else:
                suggestions.append({
                    'date': day['date'],
                    'suggestions': ['Museum visits', 'Shopping', 'Indoor activities']
                })
        
        return suggestions