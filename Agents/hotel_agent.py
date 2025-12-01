import json
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class HotelAgent:
    def __init__(self):
        self.api_key = "demo_key"
        self.base_url = "https://booking-com.p.rapidapi.com"

    def _normalize_preferences(self, preferences):
        """Ensure preferences is always a dictionary"""

        # None case
        if preferences is None:
            return {}

        # Already dictionary
        if isinstance(preferences, dict):
            return preferences

        # If string (most common cause of your error)
        if isinstance(preferences, str):
            try:
                # If JSON string
                return json.loads(preferences)
            except:
                logger.warning(f"Invalid preferences string: {preferences}. Using empty dict.")
                return {}

        # Any other type → ignore
        logger.warning(f"Unexpected preferences type: {type(preferences)}. Using empty dict.")
        return {}

    def search_hotels(
        self, destination: str, start_date: str, end_date: str,
        budget: float, travelers: int = 1, preferences: Dict = None
    ) -> List[Dict[str, Any]]:

        try:
            # 🔥 FIX: normalize input before using .get()
            preferences = self._normalize_preferences(preferences)

            # ----- MOCK HOTEL DATA -----
            mock_hotels = [
                {
                    'id': 'HT001',
                    'name': f'Luxury {destination} Resort',
                    'address': f'123 Main Street, {destination}',
                    'price_per_night': round(budget * 0.15, 2),
                    'total_price': round(budget * 0.15 * 3, 2),
                    'rating': 4.5,
                    'amenities': ['Pool', 'Spa', 'Free WiFi', 'Breakfast'],
                    'room_type': 'Deluxe King Room',
                    'distance_to_center': '1.2 km',
                    'image_url': '/static/images/hotel1.jpg'
                },
                {
                    'id': 'HT002',
                    'name': f'Budget {destination} Inn',
                    'address': f'456 Side Street, {destination}',
                    'price_per_night': round(budget * 0.08, 2),
                    'total_price': round(budget * 0.08 * 3, 2),
                    'rating': 3.8,
                    'amenities': ['Free WiFi', 'Parking', 'Air Conditioning'],
                    'room_type': 'Standard Queen Room',
                    'distance_to_center': '2.5 km',
                    'image_url': '/static/images/hotel2.jpg'
                }
            ]

            # Run filters safely
            filtered_hotels = self._filter_hotels(mock_hotels, preferences, budget)

            # Ensure safe output
            safe_hotels = [
                h for h in filtered_hotels
                if isinstance(h, dict) and 'id' in h
            ]

            logger.info(f"Found {len(safe_hotels)} hotels matching criteria")

            return safe_hotels[:3]

        except Exception as e:
            logger.error(f"Hotel search error: {str(e)}")
            return []

    def _filter_hotels(self, hotels: List[Dict], preferences: Dict, budget: float) -> List[Dict]:

        if not isinstance(hotels, list):
            logger.error("_filter_hotels received non-list input")
            return []

        filtered = hotels.copy()

        # Budget limit
        max_hotel_budget = budget * 0.5
        filtered = [h for h in filtered if h.get('total_price', 999999) <= max_hotel_budget]

        # Min rating
        min_rating = preferences.get('min_rating')
        if min_rating:
            filtered = [h for h in filtered if h.get('rating', 0) >= min_rating]

        # Amenities
        required_amenities = preferences.get('amenities', [])
        if required_amenities:
            filtered = [
                h for h in filtered
                if all(a in h.get('amenities', []) for a in required_amenities)
            ]

        return filtered
