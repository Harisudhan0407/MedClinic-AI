from datetime import datetime

class MedicalImage:
    """Medical image model for X-rays, CT scans, etc."""
    
    @staticmethod
    def create(data):
        """Create a new medical image record"""
        image = {
            'patient_id': data.get('patient_id'),
            'diagnosis_id': data.get('diagnosis_id'),
            'image_type': data.get('image_type'),  # xray, ct_scan, mri, etc.
            'body_part': data.get('body_part'),
            'file_path': data.get('file_path'),
            'file_name': data.get('file_name'),
            'file_size': data.get('file_size'),
            'metadata': data.get('metadata', {}),
            'ai_analysis': data.get('ai_analysis', ''),
            'uploaded_at': datetime.utcnow()
        }
        return image
