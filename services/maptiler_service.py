import requests
from config import Config
import logging

logger = logging.getLogger(__name__)

class MaptilerService:
    """Service for Maptiler API integration for geocoding and location services"""
    
    def __init__(self):
        self.api_key = Config.MAPTILER_API_KEY
        self.base_url = 'https://api.maptiler.com'
    
    def search_nearby_hospitals(self, latitude, longitude, radius=5000):
        """
        Search for nearby hospitals using Maptiler Geocoding API
        
        Args:
            latitude: User's latitude
            longitude: User's longitude
            radius: Search radius in meters (default 5km)
        
        Returns:
            List of nearby hospitals
        """
        try:
            # Search for hospitals using Maptiler Geocoding API
            hospitals = []
            
            # Search for different types of medical facilities
            search_terms = ['hospital', 'clinic', 'medical center', 'emergency room']
            
            for term in search_terms:
                url = f"{self.base_url}/geocoding/{term}.json"
                
                params = {
                    'key': self.api_key,
                    'proximity': f'{longitude},{latitude}',  # Maptiler uses lon,lat
                    'limit': 5,
                    'types': 'poi'  # Points of interest
                }
                
                response = requests.get(url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('features'):
                        for feature in data['features']:
                            # Extract coordinates
                            coords = feature.get('geometry', {}).get('coordinates', [])
                            if len(coords) >= 2:
                                hospital_lng, hospital_lat = coords[0], coords[1]
                                
                                # Calculate distance
                                distance = self._calculate_distance(
                                    latitude, longitude,
                                    hospital_lat, hospital_lng
                                ) * 1000  # Convert to meters
                                
                                # Only include if within radius
                                if distance <= radius:
                                    hospital = {
                                        'name': feature.get('text', 'Unknown Hospital'),
                                        'address': feature.get('place_name', ''),
                                        'latitude': hospital_lat,
                                        'longitude': hospital_lng,
                                        'distance': distance,
                                        'type': 'hospital',
                                        'phone': '',  # Maptiler doesn't provide phone numbers
                                        'rating': 0,  # Maptiler doesn't provide ratings
                                    }
                                    hospitals.append(hospital)
            
            # Remove duplicates based on name and sort by distance
            unique_hospitals = {h['name']: h for h in hospitals}.values()
            sorted_hospitals = sorted(unique_hospitals, key=lambda x: x['distance'])
            
            # Return top 10 or fallback
            return list(sorted_hospitals)[:10] if sorted_hospitals else self._get_fallback_hospitals(latitude, longitude)
                
        except Exception as e:
            logger.error(f"Error searching hospitals: {str(e)}")
            return self._get_fallback_hospitals(latitude, longitude)
    
    def reverse_geocode(self, latitude, longitude):
        """Get location name from coordinates"""
        try:
            url = f"{self.base_url}/geocoding/{longitude},{latitude}.json"
            
            params = {
                'key': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('features') and len(data['features']) > 0:
                    return data['features'][0].get('place_name', '')
            
            return None
                
        except Exception as e:
            logger.error(f"Error in reverse geocoding: {str(e)}")
            return None
    
    def _get_fallback_hospitals(self, latitude, longitude):
        """Return fallback hospital data if API fails"""
        return [
            {
                'name': 'City General Hospital',
                'address': 'Main Street, City Center',
                'latitude': latitude + 0.01,
                'longitude': longitude + 0.01,
                'distance': 1200,
                'type': 'hospital',
                'phone': '+91-XXX-XXXXXXX',
                'rating': 4.2,
                'is_fallback': True
            },
            {
                'name': 'Emergency Medical Center',
                'address': 'Hospital Road',
                'latitude': latitude - 0.01,
                'longitude': longitude + 0.01,
                'distance': 1500,
                'type': 'emergency',
                'phone': '+91-XXX-XXXXXXX',
                'rating': 4.5,
                'is_fallback': True
            },
            {
                'name': 'Community Health Clinic',
                'address': 'Park Avenue',
                'latitude': latitude + 0.005,
                'longitude': longitude - 0.005,
                'distance': 800,
                'type': 'clinic',
                'phone': '+91-XXX-XXXXXXX',
                'rating': 4.0,
                'is_fallback': True
            },
            {
                'name': 'Metro Multi-Specialty Hospital',
                'address': 'Central District',
                'latitude': latitude - 0.008,
                'longitude': longitude - 0.008,
                'distance': 1100,
                'type': 'hospital',
                'phone': '+91-XXX-XXXXXXX',
                'rating': 4.3,
                'is_fallback': True
            },
            {
                'name': 'Sunrise Medical Institute',
                'address': 'East Avenue',
                'latitude': latitude + 0.012,
                'longitude': longitude - 0.003,
                'distance': 1350,
                'type': 'hospital',
                'phone': '+91-XXX-XXXXXXX',
                'rating': 4.4,
                'is_fallback': True
            }
        ]
    
    def get_directions(self, start_lat, start_lng, end_lat, end_lng):
        """Get directions between two points"""
        try:
            # Maptiler doesn't provide routing in free tier
            # Return basic distance and estimated time
            distance_km = self._calculate_distance(start_lat, start_lng, end_lat, end_lng)
            
            # Estimate time (assuming average speed of 30 km/h in city)
            estimated_minutes = int((distance_km / 30) * 60)
            
            return {
                'distance': distance_km,
                'duration': f'Estimated {estimated_minutes} minutes',
                'route': 'Route information available on map'
            }
        except Exception as e:
            logger.error(f"Error getting directions: {str(e)}")
            return None
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate approximate distance between two points in kilometers"""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        
        return round(distance, 2)
