from flask import Blueprint, request, jsonify
from database import get_database
from models.patient import Patient
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/create', methods=['POST'])
def create_patient():
    """Create a new patient profile"""
    try:
        data = request.json
        db = get_database()
        
        # Create patient record
        patient = Patient.create(data)
        result = db.patients.insert_one(patient)
        
        patient['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True,
            'message': 'Patient created successfully',
            'patient_id': str(result.inserted_id)
        }), 201
        
    except Exception as e:
        logger.error(f"Error creating patient: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@patient_bp.route('/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get patient details"""
    try:
        db = get_database()
        patient = db.patients.find_one({'_id': ObjectId(patient_id)})
        
        if not patient:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        patient['_id'] = str(patient['_id'])
        
        return jsonify({
            'success': True,
            'patient': patient
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching patient: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@patient_bp.route('/<patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient profile"""
    try:
        data = request.json
        db = get_database()
        
        update_data = Patient.update(patient_id, data)
        result = db.patients.update_one(
            {'_id': ObjectId(patient_id)},
            update_data
        )
        
        if result.matched_count == 0:
            return jsonify({
                'success': False,
                'error': 'Patient not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Patient updated successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error updating patient: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
