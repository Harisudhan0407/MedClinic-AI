import logging

logger = logging.getLogger(__name__)

class InsuranceService:
    """Service for insurance coverage and cost estimation"""
    
    # Sample insurance providers and their coverage
    INSURANCE_PROVIDERS = {
        'star_health': {
            'name': 'Star Health Insurance',
            'coverage_percentage': 80,
            'max_coverage': 500000,
            'copay': 20
        },
        'hdfc_ergo': {
            'name': 'HDFC ERGO Health',
            'coverage_percentage': 85,
            'max_coverage': 1000000,
            'copay': 15
        },
        'icici_lombard': {
            'name': 'ICICI Lombard Health',
            'coverage_percentage': 75,
            'max_coverage': 750000,
            'copay': 25
        },
        'max_bupa': {
            'name': 'Max Bupa Health',
            'coverage_percentage': 90,
            'max_coverage': 1500000,
            'copay': 10
        },
        'none': {
            'name': 'No Insurance',
            'coverage_percentage': 0,
            'max_coverage': 0,
            'copay': 100
        }
    }
    
    # Updated costs based on 2024 India market rates
    TREATMENT_COSTS = {
        'consultation': 1000,
        'blood_test': 1000,
        'xray': 800,
        'ct_scan': 5500,
        'mri': 7000,
        'ultrasound': 1500,
        'ecg': 500,
        'minor_surgery': 50000,
        'major_surgery': 200000,
        'hospitalization_per_day': 8000,
        'icu_per_day': 20000,
        'emergency_treatment': 25000
    }
    
    # Condition-specific treatment costs (base costs for common conditions)
    CONDITION_COSTS = {
        # Common/Mild conditions
        'fever': {'base': 3000, 'range': 0.3, 'hospitalization_days': 0},
        'cold': {'base': 2500, 'range': 0.2, 'hospitalization_days': 0},
        'flu': {'base': 4000, 'range': 0.25, 'hospitalization_days': 0},
        'headache': {'base': 2000, 'range': 0.3, 'hospitalization_days': 0},
        'cough': {'base': 2500, 'range': 0.2, 'hospitalization_days': 0},
        'allergy': {'base': 3500, 'range': 0.25, 'hospitalization_days': 0},
        'gastritis': {'base': 5000, 'range': 0.3, 'hospitalization_days': 0},
        'migraine': {'base': 4000, 'range': 0.25, 'hospitalization_days': 0},
        
        # Moderate conditions
        'diabetes': {'base': 35000, 'range': 0.4, 'hospitalization_days': 1},
        'hypertension': {'base': 30000, 'range': 0.35, 'hospitalization_days': 1},
        'pneumonia': {'base': 50000, 'range': 0.4, 'hospitalization_days': 3},
        'bronchitis': {'base': 35000, 'range': 0.3, 'hospitalization_days': 2},
        'asthma': {'base': 40000, 'range': 0.35, 'hospitalization_days': 2},
        'infection': {'base': 25000, 'range': 0.4, 'hospitalization_days': 2},
        'fracture': {'base': 45000, 'range': 0.3, 'hospitalization_days': 1},
        'appendicitis': {'base': 80000, 'range': 0.3, 'hospitalization_days': 3},
        'kidney stone': {'base': 60000, 'range': 0.35, 'hospitalization_days': 2},
        'thyroid': {'base': 25000, 'range': 0.3, 'hospitalization_days': 0},
        
        # Severe conditions
        'cancer': {'base': 800000, 'range': 0.5, 'hospitalization_days': 7},
        'heart attack': {'base': 350000, 'range': 0.4, 'hospitalization_days': 7},
        'stroke': {'base': 400000, 'range': 0.45, 'hospitalization_days': 10},
        'heart disease': {'base': 300000, 'range': 0.4, 'hospitalization_days': 5},
        'kidney failure': {'base': 500000, 'range': 0.5, 'hospitalization_days': 10},
        'liver disease': {'base': 450000, 'range': 0.45, 'hospitalization_days': 8},
        'tuberculosis': {'base': 100000, 'range': 0.4, 'hospitalization_days': 14},
        'dengue': {'base': 40000, 'range': 0.35, 'hospitalization_days': 4},
        'malaria': {'base': 35000, 'range': 0.3, 'hospitalization_days': 3},
        'typhoid': {'base': 45000, 'range': 0.35, 'hospitalization_days': 5},
    }
    
    def estimate_cost(self, diagnosis_data, insurance_provider='none', additional_tests=None):
        """
        Estimate treatment cost based on diagnosis with dynamic pricing
        
        Args:
            diagnosis_data: Diagnosis information
            insurance_provider: Insurance provider code
            additional_tests: List of additional tests
        
        Returns:
            Cost estimation with insurance coverage
        """
        try:
            import random
            
            total_cost = 0
            cost_breakdown = []
            hospitalization_days = 0
            
            # Base consultation
            consultation_cost = self.TREATMENT_COSTS['consultation']
            total_cost += consultation_cost
            cost_breakdown.append({
                'item': 'Doctor Consultation',
                'cost': consultation_cost
            })
            
            # Check for condition-specific costs
            condition_matched = False
            possible_diagnoses = diagnosis_data.get('possible_diagnoses', [])
            
            if possible_diagnoses:
                for diagnosis in possible_diagnoses:
                    condition_name = diagnosis.get('condition', '').lower()
                    
                    # Try to match condition to our database
                    for condition_key, condition_info in self.CONDITION_COSTS.items():
                        if condition_key in condition_name:
                            # Apply base cost with random variation for realism
                            base_cost = condition_info['base']
                            variation = condition_info['range']
                            # Random variation between -variation and +variation
                            multiplier = 1 + random.uniform(-variation, variation)
                            treatment_cost = base_cost * multiplier
                            
                            total_cost += treatment_cost
                            cost_breakdown.append({
                                'item': f'{condition_key.title()} Treatment',
                                'cost': round(treatment_cost, 2)
                            })
                            
                            # Add hospitalization if needed
                            hospitalization_days = condition_info['hospitalization_days']
                            if hospitalization_days > 0:
                                hosp_cost = self.TREATMENT_COSTS['hospitalization_per_day'] * hospitalization_days
                                # Add some variation to hospitalization too
                                hosp_cost *= random.uniform(0.9, 1.1)
                                total_cost += hosp_cost
                                cost_breakdown.append({
                                    'item': f'Hospitalization ({hospitalization_days} days)',
                                    'cost': round(hosp_cost, 2)
                                })
                            
                            condition_matched = True
                            break
                    
                    if condition_matched:
                        break
            
            # If no specific condition matched, use severity-based estimation
            if not condition_matched and possible_diagnoses:
                max_severity = 'mild'
                for diagnosis in possible_diagnoses:
                    severity = diagnosis.get('severity', 'mild').lower()
                    if severity == 'severe':
                        max_severity = 'severe'
                        break
                    elif severity == 'moderate' and max_severity != 'severe':
                        max_severity = 'moderate'
                
                # Add treatment cost based on severity
                if max_severity == 'severe':
                    treatment_cost = self.TREATMENT_COSTS['major_surgery'] * random.uniform(0.8, 1.2)
                    hospitalization = self.TREATMENT_COSTS['hospitalization_per_day'] * 5 * random.uniform(0.9, 1.1)
                    total_cost += treatment_cost + hospitalization
                    cost_breakdown.append({
                        'item': 'Severe Condition Treatment',
                        'cost': round(treatment_cost, 2)
                    })
                    cost_breakdown.append({
                        'item': 'Hospitalization (5 days)',
                        'cost': round(hospitalization, 2)
                    })
                elif max_severity == 'moderate':
                    treatment_cost = self.TREATMENT_COSTS['minor_surgery'] * random.uniform(0.85, 1.15)
                    hospitalization = self.TREATMENT_COSTS['hospitalization_per_day'] * 2 * random.uniform(0.9, 1.1)
                    total_cost += treatment_cost + hospitalization
                    cost_breakdown.append({
                        'item': 'Moderate Condition Treatment',
                        'cost': round(treatment_cost, 2)
                    })
                    cost_breakdown.append({
                        'item': 'Hospitalization (2 days)',
                        'cost': round(hospitalization, 2)
                    })
                else:
                    # Mild - medication and follow-up
                    medication_cost = random.uniform(2000, 5000)
                    total_cost += medication_cost
                    cost_breakdown.append({
                        'item': 'Medication & Follow-up',
                        'cost': round(medication_cost, 2)
                    })
            
            # Recommended tests
            recommended_tests = diagnosis_data.get('recommended_tests', [])
            for test in recommended_tests:
                test_name = test.get('test', '').lower()
                test_cost = self._get_test_cost(test_name)
                
                # Apply urgency multiplier
                urgency = test.get('urgency', 'routine')
                if urgency == 'emergency':
                    test_cost *= 1.5
                elif urgency == 'urgent':
                    test_cost *= 1.2
                
                # Add small variation
                test_cost *= random.uniform(0.95, 1.05)
                
                if test_cost > 0:
                    total_cost += test_cost
                    cost_breakdown.append({
                        'item': test.get('test', 'Test'),
                        'cost': round(test_cost, 2)
                    })
            
            # Additional tests
            if additional_tests:
                for test in additional_tests:
                    test_cost = self._get_test_cost(test.lower())
                    if test_cost > 0:
                        # Add variation
                        test_cost *= random.uniform(0.95, 1.05)
                        total_cost += test_cost
                        cost_breakdown.append({
                            'item': test.replace('_', ' ').title(),
                            'cost': round(test_cost, 2)
                        })
            
            # Emergency level surcharge
            emergency_level = diagnosis_data.get('emergency_level', 'normal')
            if emergency_level in ['high', 'critical']:
                emergency_cost = self.TREATMENT_COSTS['emergency_treatment'] * random.uniform(0.9, 1.1)
                total_cost += emergency_cost
                cost_breakdown.append({
                    'item': 'Emergency Treatment',
                    'cost': round(emergency_cost, 2)
                })
                
                # Add ICU cost for critical cases
                if emergency_level == 'critical':
                    icu_days = 3
                    icu_cost = self.TREATMENT_COSTS['icu_per_day'] * icu_days * random.uniform(0.9, 1.1)
                    total_cost += icu_cost
                    cost_breakdown.append({
                        'item': f'ICU Care ({icu_days} days)',
                        'cost': round(icu_cost, 2)
                    })
            
            # Get insurance details
            insurance = self.INSURANCE_PROVIDERS.get(insurance_provider, self.INSURANCE_PROVIDERS['none'])
            
            # Calculate coverage
            coverage_amount = min(
                total_cost * (insurance['coverage_percentage'] / 100),
                insurance['max_coverage']
            )
            
            patient_payment = total_cost - coverage_amount
            
            return {
                'total_cost': round(total_cost, 2),
                'insurance_coverage': round(coverage_amount, 2),
                'patient_payment': round(patient_payment, 2),
                'insurance_provider': insurance['name'],
                'coverage_percentage': insurance['coverage_percentage'],
                'cost_breakdown': cost_breakdown,
                'currency': 'INR'
            }
            
        except Exception as e:
            logger.error(f"Error estimating cost: {str(e)}")
            return {
                'error': str(e),
                'total_cost': 0,
                'insurance_coverage': 0,
                'patient_payment': 0
            }
    
    def _get_test_cost(self, test_name):
        """Get cost for a specific test"""
        # Map test names to costs
        test_mapping = {
            'blood': 'blood_test',
            'x-ray': 'xray',
            'xray': 'xray',
            'ct': 'ct_scan',
            'mri': 'mri',
            'ultrasound': 'ultrasound',
            'ecg': 'ecg',
            'ekg': 'ecg'
        }
        
        for key, value in test_mapping.items():
            if key in test_name:
                return self.TREATMENT_COSTS.get(value, 0)
        
        return 2000  # Default test cost
    
    def check_coverage(self, insurance_provider, treatment_type):
        """Check if a treatment is covered by insurance"""
        insurance = self.INSURANCE_PROVIDERS.get(insurance_provider)
        
        if not insurance:
            return {
                'covered': False,
                'message': 'Insurance provider not found'
            }
        
        if insurance_provider == 'none':
            return {
                'covered': False,
                'message': 'No insurance coverage'
            }
        
        return {
            'covered': True,
            'coverage_percentage': insurance['coverage_percentage'],
            'max_coverage': insurance['max_coverage'],
            'copay': insurance['copay'],
            'provider': insurance['name']
        }
    
    def get_insurance_providers(self):
        """Get list of available insurance providers"""
        providers = []
        for code, info in self.INSURANCE_PROVIDERS.items():
            if code != 'none':
                providers.append({
                    'code': code,
                    'name': info['name'],
                    'coverage_percentage': info['coverage_percentage'],
                    'max_coverage': info['max_coverage']
                })
        return providers
