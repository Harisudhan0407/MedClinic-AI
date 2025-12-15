from datetime import datetime

class AmbulanceBooking:
    """Ambulance booking model"""
    
    @staticmethod
    def create(data):
        """Create a new ambulance booking"""
        booking = {
            'patient_id': data.get('patient_id'),
            'patient_name': data.get('patient_name'),
            'patient_phone': data.get('patient_phone'),
            'pickup_location': data.get('pickup_location', {}),
            'destination': data.get('destination', {}),
            'emergency_type': data.get('emergency_type'),
            'severity': data.get('severity', 'moderate'),
            'additional_info': data.get('additional_info', ''),
            'status': 'pending',  # pending, confirmed, en_route, completed, cancelled
            'ambulance_id': data.get('ambulance_id'),
            'estimated_arrival': data.get('estimated_arrival'),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        return booking
    
    @staticmethod
    def update_status(booking_id, status, additional_data=None):
        """Update booking status"""
        update_data = {
            'status': status,
            'updated_at': datetime.utcnow()
        }
        if additional_data:
            update_data.update(additional_data)
        return {'$set': update_data}
