import logging
import random

logger = logging.getLogger(__name__)

class DemoDiagnosisService:
    """Demo diagnosis service with realistic responses when Gemini API is unavailable"""
    
    # Common symptoms and their likely diagnoses
    SYMPTOM_DATABASE = {
        'fever': {
            'diagnoses': [
                {
                    'condition': 'Viral Fever',
                    'confidence': 75,
                    'description': 'Common viral infection causing elevated body temperature, usually resolves within 3-5 days',
                    'severity': 'mild'
                },
                {
                    'condition': 'Influenza',
                    'confidence': 60,
                    'description': 'Flu infection with fever, body aches, and fatigue',
                    'severity': 'moderate'
                }
            ],
            'tests': [
                {'test': 'Complete Blood Count (CBC)', 'reason': 'To check for infection markers', 'urgency': 'routine'},
                {'test': 'Throat Swab', 'reason': 'To identify bacterial or viral infection', 'urgency': 'routine'}
            ],
            'specialists': ['General Physician', 'Internal Medicine']
        },
        'headache': {
            'diagnoses': [
                {
                    'condition': 'Tension Headache',
                    'confidence': 70,
                    'description': 'Common headache caused by stress, muscle tension, or poor posture',
                    'severity': 'mild'
                },
                {
                    'condition': 'Migraine',
                    'confidence': 55,
                    'description': 'Severe headache often accompanied by sensitivity to light and sound',
                    'severity': 'moderate'
                }
            ],
            'tests': [
                {'test': 'Blood Pressure Check', 'reason': 'To rule out hypertension', 'urgency': 'routine'},
                {'test': 'Eye Examination', 'reason': 'To check for vision-related issues', 'urgency': 'routine'}
            ],
            'specialists': ['Neurologist', 'General Physician']
        },
        'cough': {
            'diagnoses': [
                {
                    'condition': 'Upper Respiratory Infection',
                    'confidence': 80,
                    'description': 'Common cold or viral infection affecting the respiratory tract',
                    'severity': 'mild'
                },
                {
                    'condition': 'Bronchitis',
                    'confidence': 50,
                    'description': 'Inflammation of the bronchial tubes causing persistent cough',
                    'severity': 'moderate'
                }
            ],
            'tests': [
                {'test': 'Chest X-Ray', 'reason': 'To check for lung infections or abnormalities', 'urgency': 'routine'},
                {'test': 'Sputum Culture', 'reason': 'To identify bacterial infection', 'urgency': 'routine'}
            ],
            'specialists': ['Pulmonologist', 'General Physician']
        },
        'chest pain': {
            'diagnoses': [
                {
                    'condition': 'Gastroesophageal Reflux (GERD)',
                    'confidence': 65,
                    'description': 'Acid reflux causing chest discomfort, often mistaken for heart issues',
                    'severity': 'moderate'
                },
                {
                    'condition': 'Musculoskeletal Pain',
                    'confidence': 60,
                    'description': 'Chest wall pain from muscle strain or injury',
                    'severity': 'mild'
                },
                {
                    'condition': 'Cardiac Concern',
                    'confidence': 40,
                    'description': 'Potential heart-related issue requiring immediate evaluation',
                    'severity': 'severe'
                }
            ],
            'tests': [
                {'test': 'ECG (Electrocardiogram)', 'reason': 'To rule out cardiac issues', 'urgency': 'urgent'},
                {'test': 'Chest X-Ray', 'reason': 'To check heart and lung condition', 'urgency': 'urgent'},
                {'test': 'Cardiac Enzymes', 'reason': 'To detect heart muscle damage', 'urgency': 'urgent'}
            ],
            'specialists': ['Cardiologist', 'Emergency Medicine'],
            'emergency_level': 'high'
        },
        'abdominal pain': {
            'diagnoses': [
                {
                    'condition': 'Gastritis',
                    'confidence': 70,
                    'description': 'Inflammation of the stomach lining causing pain and discomfort',
                    'severity': 'moderate'
                },
                {
                    'condition': 'Indigestion',
                    'confidence': 65,
                    'description': 'Digestive discomfort often related to diet or eating habits',
                    'severity': 'mild'
                }
            ],
            'tests': [
                {'test': 'Ultrasound Abdomen', 'reason': 'To check for organ abnormalities', 'urgency': 'routine'},
                {'test': 'Blood Tests', 'reason': 'To check for infection or inflammation', 'urgency': 'routine'}
            ],
            'specialists': ['Gastroenterologist', 'General Physician']
        }
    }
    
    def analyze_symptoms(self, symptoms_text):
        """
        Analyze symptoms and return realistic diagnosis
        
        Args:
            symptoms_text: Patient's symptom description
            
        Returns:
            Dictionary with diagnosis analysis
        """
        try:
            symptoms_lower = symptoms_text.lower()
            
            # Find matching symptoms
            matched_diagnoses = []
            matched_tests = []
            matched_specialists = set()
            emergency_level = 'normal'
            
            for keyword, data in self.SYMPTOM_DATABASE.items():
                if keyword in symptoms_lower:
                    matched_diagnoses.extend(data['diagnoses'])
                    matched_tests.extend(data['tests'])
                    matched_specialists.update(data['specialists'])
                    if data.get('emergency_level'):
                        emergency_level = data['emergency_level']
            
            # If no matches, provide general response
            if not matched_diagnoses:
                matched_diagnoses = [{
                    'condition': 'General Health Concern',
                    'confidence': 60,
                    'description': 'Based on your symptoms, a comprehensive medical evaluation is recommended to determine the underlying cause.',
                    'severity': 'moderate'
                }]
                matched_tests = [
                    {'test': 'Complete Blood Count', 'reason': 'To assess overall health', 'urgency': 'routine'},
                    {'test': 'General Physical Examination', 'reason': 'To evaluate symptoms comprehensively', 'urgency': 'routine'}
                ]
                matched_specialists = ['General Physician']
            
            # Remove duplicate tests
            unique_tests = []
            seen_tests = set()
            for test in matched_tests:
                if test['test'] not in seen_tests:
                    unique_tests.append(test)
                    seen_tests.add(test['test'])
            
            # Sort diagnoses by confidence
            matched_diagnoses.sort(key=lambda x: x['confidence'], reverse=True)
            
            # Take top 3 diagnoses
            top_diagnoses = matched_diagnoses[:3]
            
            return {
                'possible_diagnoses': top_diagnoses,
                'recommended_tests': unique_tests[:5],  # Top 5 tests
                'recommended_specialists': list(matched_specialists)[:3],  # Top 3 specialists
                'critical_flags': ['Seek immediate medical attention'] if emergency_level in ['high', 'critical'] else [],
                'emergency_level': emergency_level,
                'general_advice': 'This is a preliminary AI analysis. Please consult with a qualified healthcare professional for accurate diagnosis and treatment. Do not use this as a substitute for professional medical advice.',
                'demo_mode': True
            }
            
        except Exception as e:
            logger.error(f"Error in demo diagnosis: {str(e)}")
            return {
                'possible_diagnoses': [{
                    'condition': 'Medical Evaluation Needed',
                    'confidence': 50,
                    'description': 'Please consult a healthcare professional for proper evaluation.',
                    'severity': 'moderate'
                }],
                'recommended_tests': [{
                    'test': 'General Health Check',
                    'reason': 'Comprehensive health assessment',
                    'urgency': 'routine'
                }],
                'recommended_specialists': ['General Physician'],
                'critical_flags': [],
                'emergency_level': 'normal',
                'general_advice': 'Please schedule an appointment with a healthcare provider.',
                'error': str(e)
            }
