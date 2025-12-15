import google.generativeai as genai
from config import Config
import json
import logging
from services.demo_diagnosis_service import DemoDiagnosisService

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for Gemini AI integration"""
    
    def __init__(self):
        self.demo_service = DemoDiagnosisService()
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def analyze_symptoms(self, symptoms, medical_history=None, language='en'):
        """
        Analyze patient symptoms and provide diagnosis suggestions
        
        Args:
            symptoms: List of symptoms or symptom description
            medical_history: Patient's medical history
            language: Language code for response
        
        Returns:
            Dictionary with diagnosis analysis
        """
        try:
            # Build the prompt
            prompt = self._build_diagnosis_prompt(symptoms, medical_history, language)
            
            logger.info(f"Sending prompt to Gemini AI for symptoms: {symptoms[:100]}...")
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            logger.info(f"Received response from Gemini AI")
            logger.debug(f"Raw response text: {response.text[:500]}...")
            
            # Parse the response
            analysis = self._parse_diagnosis_response(response.text)
            
            logger.info(f"Parsed analysis with {len(analysis.get('possible_diagnoses', []))} diagnoses")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {str(e)}", exc_info=True)
            
            # Check if it's a quota error
            if '429' in str(e) or 'quota' in str(e).lower():
                logger.warning("Gemini API quota exceeded, using demo diagnosis service")
                return self.demo_service.analyze_symptoms(symptoms)
            
            # For other errors, return meaningful fallback data
            return {
                'possible_diagnoses': [{
                    'condition': 'Medical Evaluation Needed',
                    'confidence': 50,
                    'description': f'Unable to analyze symptoms at this time. Please consult a healthcare professional.',
                    'severity': 'moderate'
                }],
                'recommended_tests': [{
                    'test': 'General Physical Examination',
                    'reason': 'To properly assess your symptoms',
                    'urgency': 'routine'
                }],
                'recommended_specialists': ['General Physician'],
                'critical_flags': [],
                'emergency_level': 'normal',
                'general_advice': 'Please schedule an appointment with a healthcare provider to discuss your symptoms.',
                'error': str(e)
            }
    
    def _build_diagnosis_prompt(self, symptoms, medical_history, language):
        """Build the prompt for Gemini AI"""
        
        language_map = {
            'en': 'English',
            'hi': 'Hindi',
            'ta': 'Tamil',
            'te': 'Telugu',
            'es': 'Spanish'
        }
        
        lang_name = language_map.get(language, 'English')
        
        prompt = f"""You are an AI medical assistant helping with preliminary diagnosis. 
Analyze the following patient information and provide a detailed medical assessment.

IMPORTANT: 
- This is for informational purposes only and NOT a replacement for professional medical advice
- Always recommend consulting a healthcare professional
- Flag any critical or emergency conditions
- Provide confidence scores (0-100) for each possible diagnosis
- Respond in {lang_name}

Patient Symptoms:
{symptoms}
"""
        
        if medical_history:
            prompt += f"\nMedical History:\n{json.dumps(medical_history, indent=2)}\n"
        
        prompt += """
Please provide your analysis in the following JSON format:
{
    "possible_diagnoses": [
        {
            "condition": "condition name",
            "confidence": 85,
            "description": "brief description",
            "severity": "mild/moderate/severe"
        }
    ],
    "recommended_tests": [
        {
            "test": "test name",
            "reason": "why this test is recommended",
            "urgency": "routine/urgent/emergency"
        }
    ],
    "recommended_specialists": ["specialist type"],
    "critical_flags": ["any critical conditions or red flags"],
    "emergency_level": "normal/moderate/high/critical",
    "general_advice": "general health advice",
    "disclaimer": "medical disclaimer"
}

Provide ONLY the JSON response, no additional text.
"""
        return prompt
    
    def _parse_diagnosis_response(self, response_text):
        """Parse Gemini response into structured format"""
        try:
            # Try to extract JSON from response
            response_text = response_text.strip()
            
            # Remove markdown code blocks if present
            if '```json' in response_text:
                # Extract content between ```json and ```
                start = response_text.find('```json') + 7
                end = response_text.find('```', start)
                response_text = response_text[start:end].strip()
            elif response_text.startswith('```'):
                # Handle generic code blocks
                lines = response_text.split('\n')
                response_text = '\n'.join(lines[1:-1]).strip()
            
            # Parse JSON
            analysis = json.loads(response_text)
            
            # Ensure all required fields exist with defaults
            if 'possible_diagnoses' not in analysis or not analysis['possible_diagnoses']:
                analysis['possible_diagnoses'] = [{
                    'condition': 'General Health Concern',
                    'confidence': 60,
                    'description': 'Based on the symptoms provided, further medical evaluation is recommended.',
                    'severity': 'moderate'
                }]
            
            if 'recommended_tests' not in analysis or not analysis['recommended_tests']:
                analysis['recommended_tests'] = [{
                    'test': 'General Physical Examination',
                    'reason': 'To assess overall health and identify any underlying conditions',
                    'urgency': 'routine'
                }]
            
            if 'recommended_specialists' not in analysis or not analysis['recommended_specialists']:
                analysis['recommended_specialists'] = ['General Physician']
            
            if 'critical_flags' not in analysis:
                analysis['critical_flags'] = []
            
            if 'emergency_level' not in analysis:
                analysis['emergency_level'] = 'normal'
            
            if 'general_advice' not in analysis:
                analysis['general_advice'] = 'Please consult with a healthcare professional for proper diagnosis and treatment.'
            
            return analysis
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            logger.error(f"Response text: {response_text}")
            
            # Return meaningful fallback data instead of empty arrays
            return {
                'possible_diagnoses': [{
                    'condition': 'Medical Evaluation Needed',
                    'confidence': 50,
                    'description': 'Unable to provide specific diagnosis. Please consult a healthcare professional for proper evaluation.',
                    'severity': 'moderate'
                }],
                'recommended_tests': [{
                    'test': 'Comprehensive Health Check',
                    'reason': 'To properly assess your symptoms and overall health',
                    'urgency': 'routine'
                }],
                'recommended_specialists': ['General Physician', 'Family Medicine'],
                'critical_flags': [],
                'emergency_level': 'normal',
                'general_advice': 'Please schedule an appointment with a healthcare provider to discuss your symptoms.',
                'raw_response': response_text[:500],  # Include first 500 chars for debugging
                'parse_error': str(e)
            }
    
    def analyze_medical_image(self, image_path, image_type, symptoms=None):
        """
        Analyze medical images (X-ray, CT scan)
        
        Args:
            image_path: Path to the image file
            image_type: Type of image (xray, ct_scan, etc.)
            symptoms: Related symptoms
        
        Returns:
            Analysis of the medical image
        """
        try:
            # For now, return a placeholder
            # In production, you would use Gemini's vision capabilities
            return {
                'image_type': image_type,
                'analysis': 'Image uploaded successfully. Professional radiologist review recommended.',
                'findings': [],
                'recommendations': ['Consult with a radiologist for detailed analysis']
            }
        except Exception as e:
            logger.error(f"Error analyzing medical image: {str(e)}")
            return {
                'error': str(e),
                'analysis': 'Failed to analyze image'
            }
