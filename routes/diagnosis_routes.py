from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from database import get_database
from models.diagnosis import Diagnosis
from models.medical_image import MedicalImage
from services.gemini_service import GeminiService
from bson import ObjectId
import os
import logging

logger = logging.getLogger(__name__)

diagnosis_bp = Blueprint('diagnosis', __name__)
gemini_service = GeminiService()

@diagnosis_bp.route('/analyze', methods=['POST'])
def analyze_symptoms():
    """Analyze patient symptoms using Gemini AI"""
    try:
        data = request.json
        
        symptoms = data.get('symptoms', '')
        patient_id = data.get('patient_id')
        language = data.get('language', 'en')
        
        # Get patient medical history if patient_id provided
        medical_history = None
        if patient_id:
            db = get_database()
            patient = db.patients.find_one({'_id': ObjectId(patient_id)})
            if patient:
                medical_history = {
                    'age': patient.get('age'),
                    'gender': patient.get('gender'),
                    'medical_history': patient.get('medical_history', []),
                    'allergies': patient.get('allergies', []),
                    'current_medications': patient.get('current_medications', []),
                    'chronic_conditions': patient.get('chronic_conditions', [])
                }
        
        # Analyze symptoms with Gemini AI
        analysis = gemini_service.analyze_symptoms(symptoms, medical_history, language)
        
        # Create diagnosis record
        diagnosis_data = {
            'patient_id': patient_id,
            'symptoms': symptoms if isinstance(symptoms, list) else [symptoms],
            'symptom_description': symptoms if isinstance(symptoms, str) else ', '.join(symptoms),
            'ai_analysis': analysis,
            'possible_diagnoses': analysis.get('possible_diagnoses', []),
            'recommended_tests': analysis.get('recommended_tests', []),
            'recommended_specialists': analysis.get('recommended_specialists', []),
            'critical_flags': analysis.get('critical_flags', []),
            'emergency_level': analysis.get('emergency_level', 'normal'),
            'language': language
        }
        
        diagnosis = Diagnosis.create(diagnosis_data)
        db = get_database()
        result = db.diagnoses.insert_one(diagnosis)
        
        diagnosis['_id'] = str(result.inserted_id)
        diagnosis = Diagnosis.format_response(diagnosis)
        
        return jsonify({
            'success': True,
            'diagnosis': diagnosis,
            'analysis': analysis
        }), 200
        
    except Exception as e:
        logger.error(f"Error analyzing symptoms: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@diagnosis_bp.route('/history/<patient_id>', methods=['GET'])
def get_diagnosis_history(patient_id):
    """Get diagnosis history for a patient"""
    try:
        db = get_database()
        diagnoses = list(db.diagnoses.find({'patient_id': patient_id}).sort('created_at', -1))
        
        for diagnosis in diagnoses:
            diagnosis = Diagnosis.format_response(diagnosis)
        
        return jsonify({
            'success': True,
            'diagnoses': diagnoses
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching diagnosis history: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@diagnosis_bp.route('/upload-image', methods=['POST'])
def upload_medical_image():
    """Upload medical image (X-ray, CT scan)"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No image file provided'
            }), 400
        
        file = request.files['image']
        patient_id = request.form.get('patient_id')
        diagnosis_id = request.form.get('diagnosis_id')
        image_type = request.form.get('image_type', 'xray')
        body_part = request.form.get('body_part', '')
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Create upload directory if it doesn't exist
        upload_dir = 'static/uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        # Create medical image record
        image_data = {
            'patient_id': patient_id,
            'diagnosis_id': diagnosis_id,
            'image_type': image_type,
            'body_part': body_part,
            'file_path': filepath,
            'file_name': filename,
            'file_size': os.path.getsize(filepath)
        }
        
        image = MedicalImage.create(image_data)
        db = get_database()
        result = db.medical_images.insert_one(image)
        
        return jsonify({
            'success': True,
            'message': 'Image uploaded successfully',
            'image_id': str(result.inserted_id),
            'file_path': filepath
        }), 201
        
    except Exception as e:
        logger.error(f"Error uploading image: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
