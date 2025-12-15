from flask import Blueprint, request, jsonify
from database import get_database
from models.ambulance_booking import AmbulanceBooking
from services.maptiler_service import MaptilerService
from bson import ObjectId
import logging

logger = logging.getLogger(__name__)

emergency_bp = Blueprint('emergency', __name__)
location_service = MaptilerService()

@emergency_bp.route('/book-ambulance', methods=['POST'])
def book_ambulance():
    """Book an ambulance"""
    try:
        data = request.json
        db = get_database()
        
        # Create ambulance booking
        booking = AmbulanceBooking.create(data)
        result = db.ambulance_bookings.insert_one(booking)
        
        booking['_id'] = str(result.inserted_id)
        
        return jsonify({
            'success': True,
            'message': 'Ambulance booking created successfully',
            'booking_id': str(result.inserted_id),
            'status': 'pending',
            'estimated_arrival': '15-20 minutes'
        }), 201
        
    except Exception as e:
        logger.error(f"Error booking ambulance: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@emergency_bp.route('/nearby-hospitals', methods=['GET'])
def get_nearby_hospitals():
    """Get nearby hospitals using Maptiler API"""
    try:
        latitude = float(request.args.get('latitude'))
        longitude = float(request.args.get('longitude'))
        radius = int(request.args.get('radius', 5000))
        
        hospitals = location_service.search_nearby_hospitals(latitude, longitude, radius)
        
        return jsonify({
            'success': True,
            'hospitals': hospitals,
            'count': len(hospitals)
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching nearby hospitals: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@emergency_bp.route('/ambulance-status/<booking_id>', methods=['GET'])
def get_ambulance_status(booking_id):
    """Get ambulance booking status"""
    try:
        db = get_database()
        booking = db.ambulance_bookings.find_one({'_id': ObjectId(booking_id)})
        
        if not booking:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        booking['_id'] = str(booking['_id'])
        
        return jsonify({
            'success': True,
            'booking': booking
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching ambulance status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@emergency_bp.route('/update-ambulance-status/<booking_id>', methods=['PUT'])
def update_ambulance_status(booking_id):
    """Update ambulance booking status"""
    try:
        data = request.json
        status = data.get('status')
        
        db = get_database()
        update_data = AmbulanceBooking.update_status(booking_id, status, data)
        
        result = db.ambulance_bookings.update_one(
            {'_id': ObjectId(booking_id)},
            update_data
        )
        
        if result.matched_count == 0:
            return jsonify({
                'success': False,
                'error': 'Booking not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Status updated successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error updating ambulance status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
