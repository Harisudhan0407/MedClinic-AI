from datetime import datetime
from bson import ObjectId

class Patient:
    """Patient data model"""
    
    @staticmethod
    def create(data):
        """Create a new patient record"""
        patient = {
            'name': data.get('name'),
            'age': data.get('age'),
            'gender': data.get('gender'),
            'email': data.get('email'),
            'phone': data.get('phone'),
            'blood_group': data.get('blood_group'),
            'medical_history': data.get('medical_history', []),
            'allergies': data.get('allergies', []),
            'current_medications': data.get('current_medications', []),
            'chronic_conditions': data.get('chronic_conditions', []),
            'emergency_contact': data.get('emergency_contact', {}),
            'insurance_info': data.get('insurance_info', {}),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        return patient
    
    @staticmethod
    def update(patient_id, data):
        """Update patient record"""
        update_data = {
            'updated_at': datetime.utcnow()
        }
        
        # Update only provided fields
        allowed_fields = ['name', 'age', 'gender', 'email', 'phone', 'blood_group',
                         'medical_history', 'allergies', 'current_medications',
                         'chronic_conditions', 'emergency_contact', 'insurance_info']
        
        for field in allowed_fields:
            if field in data:
                update_data[field] = data[field]
        
        return {'$set': update_data}
