import random
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ItineraryAgent:
    def __init__(self):
        self.activity_templates = self._load_activity_templates()

    def create_itinerary(self, destination: str, start_date: str, end_date: str,
                         flight_options: List[Dict], hotel_options: List[Dict],
                         weather_info: Any, preferences: Any, num_days: int = None) -> Dict[str, Any]:
        try:
            # ----------------------------
            # Handle preferences
            # ----------------------------
            if isinstance(preferences, str):
                preferences = {"type": preferences}
            if not isinstance(preferences, dict):
                preferences = {}

            if isinstance(weather_info, str):
                try:
                    weather_info = {"forecast": weather_info}
                except:
                    weather_info = {}
            if not isinstance(weather_info, dict):
                weather_info = {}

            weather_info.setdefault("forecast", [])
            weather_info.setdefault("considerations", [])

            # ----------------------------
            # Dates & duration
            # ----------------------------
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            total_days = (end - start).days
            if num_days is not None and isinstance(num_days, int):
                duration_days = num_days
            else:
                duration_days = max(total_days, 1)

            # ----------------------------
            # Pick best flight + hotel
            # ----------------------------
            selected_flight = self._select_best_flight(flight_options, preferences)
            selected_hotel = self._select_best_hotel(hotel_options, preferences)

            # ----------------------------
            # Generate activities
            # ----------------------------
            daily_activities = self._generate_activities(destination, start, duration_days, preferences)

            # ----------------------------
            # Calculate total cost
            # ----------------------------
            total_cost = self._calculate_total_cost(selected_flight, selected_hotel, daily_activities)

            itinerary = {
                "destination": destination,
                "start_date": start_date,
                "end_date": end_date,
                "days": duration_days,
                "schedule": daily_activities,
                "selected_flight": selected_flight,
                "selected_hotel": selected_hotel,
                "weather_considerations": weather_info.get("considerations", []),
                "total_cost": total_cost,
            }

            logger.info(f"Created itinerary for {destination} ({duration_days} days)")
            return itinerary

        except Exception as e:
            logger.error(f"Itinerary creation error: {str(e)}", exc_info=True)
            return {}

    # ----------------------------
    # Helpers
    # ----------------------------
    def _select_best_flight(self, flights: List[Dict], preferences: Dict) -> Dict:
        if not flights:
            return {}
        for f in flights:
            f.setdefault("from", f.get("origin", ""))
            f.setdefault("to", f.get("destination", ""))
            f.setdefault("price", 0)
        return min(flights, key=lambda f: f.get("price", float('inf')))

    def _select_best_hotel(self, hotels: List[Dict], preferences: Dict) -> Dict:
        if not hotels:
            return {}
        for h in hotels:
            h.setdefault("price", 0)
            h.setdefault("rating", 0)
        hotels.sort(key=lambda h: (-h.get("rating", 0), h.get("price", 0)))
        return hotels[0]

    def _generate_activities(self, destination: str, start_date: datetime,
                             duration: int, preferences: Dict) -> List[Dict]:
        all_activities = [
            "Explore City Center",
            "Lunch at Local Restaurant",
            "Museum Tour",
            "Visit Eiffel Tower",
            "Seine River Cruise",
            "Shopping at Champs-Élysées",
            "Wine Tasting",
            "Visit Montmartre",
            "Day Trip to Versailles",
            "Relax at a Café",
            "Nature Walk / Scenic Spot",
            "Evening Cultural Experience",
            "Visit Historical Landmarks"
        ]
        schedule = []
        for day in range(duration):
            date = (start_date + timedelta(days=day)).strftime("%Y-%m-%d")
            daily_acts = random.sample(all_activities, 3)
            day_plan = [
                {"time": "09:00", "activity": daily_acts[0], "cost": random.randint(0, 30)},
                {"time": "13:00", "activity": daily_acts[1], "cost": random.randint(10, 50)},
                {"time": "15:00", "activity": daily_acts[2], "cost": random.randint(5, 40)},
            ]
            schedule.append({
                "day": f"Day {day+1}",
                "date": date,
                "activities": day_plan
            })
        return schedule

    def _calculate_total_cost(self, flight: Dict, hotel: Dict, activities: List[Dict]) -> float:
        flight_cost = flight.get("price", 0)
        hotel_cost = hotel.get("price", 0)
        activities_cost = sum(act.get("cost", 0) for day in activities for act in day["activities"])
        return flight_cost + hotel_cost + activities_cost

    def _load_activity_templates(self) -> Dict:
        return {
            "beach": ["Beach relaxation", "Water sports", "Sunset watching"],
            "city": ["City tour", "Museum visits", "Shopping"],
            "mountain": ["Hiking", "Nature walks", "Scenic views"]
        }
