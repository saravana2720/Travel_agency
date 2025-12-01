from flask import Flask, render_template, request, jsonify, session
import os
from datetime import datetime
from Agents.flight_agent import FlightAgent
from Agents.hotel_agent import HotelAgent
from Agents.itinerary_agent import ItineraryAgent
from Agents.weather_agent import WeatherAgent
import logging

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Template/static paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')

# Initialize agents
flight_agent = FlightAgent()
hotel_agent = HotelAgent()
itinerary_agent = ItineraryAgent()
weather_agent = WeatherAgent()

# Helper: convert objects to dicts
def to_dict(obj):
    if isinstance(obj, list):
        return [to_dict(o) for o in obj]
    if hasattr(obj, "__dict__"):
        return {k: to_dict(v) for k, v in obj.__dict__.items()}
    return obj

# Travel Coordinator
class TravelCoordinator:
    def __init__(self):
        self.agents = {
            'flight': flight_agent,
            'hotel': hotel_agent,
            'itinerary': itinerary_agent,
            'weather': weather_agent
        }

    def coordinate_travel_plan(self, user_request):
        try:
            destination = user_request.get('destination')
            budget = user_request.get('budget')
            travelers = user_request.get('travelers', 1)
            start_date = user_request.get('start_date')
            end_date = user_request.get('end_date')
            preferences = user_request.get('preferences', {})
            num_days = user_request.get('num_days')

            # Convert string preferences to dict if needed
            if isinstance(preferences, str):
                preferences = {"type": preferences}

            # Get data from agents
            flights = self.agents['flight'].search_flights(destination, start_date, end_date, budget, travelers)
            hotels = self.agents['hotel'].search_hotels(destination, start_date, end_date, budget, travelers, preferences)
            weather = self.agents['weather'].get_weather_forecast(destination, start_date, end_date)

            itinerary = self.agents['itinerary'].create_itinerary(
                destination, start_date, end_date,
                flights, hotels, weather, preferences, num_days=num_days
            )

            return {
                'status': 'success',
                'itinerary': to_dict(itinerary),
                'flight_options': to_dict(flights),
                'hotel_options': to_dict(hotels),
                'weather_info': to_dict(weather)
            }

        except Exception as e:
            logger.error(f"Error in travel coordination: {str(e)}")
            return {'status': 'error', 'message': str(e)}

coordinator = TravelCoordinator()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search_travel():
    try:
        data = request.get_json()

        # Validate required fields
        required_fields = ['destination', 'budget', 'start_date']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400

        # Handle preferences string -> dict
        preferences = data.get('preferences', {})
        if isinstance(preferences, str):
            preferences = {"type": preferences}

        # num_days optional
        num_days = data.get('num_days')
        if isinstance(num_days, str) and num_days.isdigit():
            num_days = int(num_days)

        # Run coordination
        result = coordinator.coordinate_travel_plan({
            **data,
            "preferences": preferences,
            "num_days": num_days
        })

        # Save in session
        session['last_search'] = result
        return jsonify(result)

    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/itinerary/<itinerary_id>')
def get_itinerary(itinerary_id):
    last_search = session.get('last_search', {})
    return render_template('results.html', result=last_search)

@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
