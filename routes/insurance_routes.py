from flask import Blueprint, request, jsonify
from services.insurance_service import InsuranceService
import logging

logger = logging.getLogger(__name__)

insurance_bp = Blueprint('insurance', __name__)
insurance_service = InsuranceService()

@insurance_bp.route('/estimate', methods=['POST'])
def estimate_cost():
    """Estimate treatment cost with insurance coverage"""
    try:
        data = request.json
        
        diagnosis_data = data.get('diagnosis_data', {})
        insurance_provider = data.get('insurance_provider', 'none')
        additional_tests = data.get('additional_tests', [])
        
        estimation = insurance_service.estimate_cost(
            diagnosis_data,
            insurance_provider,
            additional_tests
        )
        
        return jsonify({
            'success': True,
            'estimation': estimation
        }), 200
        
    except Exception as e:
        logger.error(f"Error estimating cost: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@insurance_bp.route('/check-coverage', methods=['POST'])
def check_coverage():
    """Check insurance coverage for a treatment"""
    try:
        data = request.json
        
        insurance_provider = data.get('insurance_provider')
        treatment_type = data.get('treatment_type')
        
        coverage = insurance_service.check_coverage(insurance_provider, treatment_type)
        
        return jsonify({
            'success': True,
            'coverage': coverage
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking coverage: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@insurance_bp.route('/providers', methods=['GET'])
def get_providers():
    """Get list of insurance providers"""
    try:
        providers = insurance_service.get_insurance_providers()
        
        return jsonify({
            'success': True,
            'providers': providers
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching providers: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
