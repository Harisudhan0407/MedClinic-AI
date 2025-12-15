// Main JavaScript - Theme, Language, API calls
const API_BASE_URL = window.location.origin;

// State management
const state = {
    currentLanguage: localStorage.getItem('language') || 'en',
    currentTheme: localStorage.getItem('theme') || 'light',
    patientId: localStorage.getItem('patientId') || null,
    currentDiagnosis: null
};

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    initializeLanguage();
    updateUILanguage();
});

// Theme Management
function initializeTheme() {
    document.documentElement.setAttribute('data-theme', state.currentTheme);
}

function toggleTheme() {
    state.currentTheme = state.currentTheme === 'light' ? 'dark' : 'light';
    localStorage.setItem('theme', state.currentTheme);
    document.documentElement.setAttribute('data-theme', state.currentTheme);
}

// Language Management
function initializeLanguage() {
    const savedLang = localStorage.getItem('language');
    if (savedLang) {
        state.currentLanguage = savedLang;
    }
}

function changeLanguage(lang) {
    state.currentLanguage = lang;
    localStorage.setItem('language', lang);
    updateUILanguage();
}

function updateUILanguage() {
    const elements = document.querySelectorAll('[data-i18n]');
    elements.forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[state.currentLanguage] && translations[state.currentLanguage][key]) {
            if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
                el.placeholder = translations[state.currentLanguage][key];
            } else {
                el.textContent = translations[state.currentLanguage][key];
            }
        }
    });
}

function t(key) {
    return translations[state.currentLanguage]?.[key] || key;
}

// API Helper Functions
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error || 'API request failed');
        }

        return result;
    } catch (error) {
        console.error('API Error:', error);
        showNotification(error.message, 'error');
        throw error;
    }
}

// Notification System
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 1rem 1.5rem;
    background: var(--bg-card);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-xl);
    z-index: 10000;
    animation: fadeIn 0.3s ease;
    border-left: 4px solid var(--${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'primary'}-color);
  `;
    notification.textContent = message;
    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'fadeOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Loading Spinner
function showLoading(container) {
    const spinner = document.createElement('div');
    spinner.className = 'spinner';
    spinner.id = 'loading-spinner';
    container.appendChild(spinner);
}

function hideLoading() {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) spinner.remove();
}

// Form Validation
function validateForm(formId) {
    const form = document.getElementById(formId);
    const inputs = form.querySelectorAll('[required]');
    let isValid = true;

    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = 'var(--danger-color)';
            isValid = false;
        } else {
            input.style.borderColor = 'var(--border-color)';
        }
    });

    return isValid;
}

// Patient Management
async function createPatient(patientData) {
    try {
        const result = await apiCall('/api/patient/create', 'POST', patientData);
        state.patientId = result.patient_id;
        localStorage.setItem('patientId', result.patient_id);
        showNotification('Patient profile created successfully', 'success');
        return result;
    } catch (error) {
        console.error('Error creating patient:', error);
    }
}

async function getPatient(patientId) {
    try {
        const result = await apiCall(`/api/patient/${patientId}`);
        return result.patient;
    } catch (error) {
        console.error('Error fetching patient:', error);
    }
}

// Diagnosis Functions
async function analyzeSymptoms(symptomsData) {
    try {
        const data = {
            symptoms: symptomsData.symptoms,
            patient_id: state.patientId,
            language: state.currentLanguage
        };

        const result = await apiCall('/api/diagnosis/analyze', 'POST', data);
        state.currentDiagnosis = result.diagnosis;
        return result;
    } catch (error) {
        console.error('Error analyzing symptoms:', error);
    }
}

// Image Upload
async function uploadMedicalImage(file, imageType, bodyPart) {
    try {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('patient_id', state.patientId || '');
        formData.append('image_type', imageType);
        formData.append('body_part', bodyPart);

        const response = await fetch(`${API_BASE_URL}/api/diagnosis/upload-image`, {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        if (result.success) {
            showNotification('Image uploaded successfully', 'success');
            return result;
        } else {
            throw new Error(result.error);
        }
    } catch (error) {
        console.error('Error uploading image:', error);
        showNotification('Failed to upload image', 'error');
    }
}

// Emergency Services
async function bookAmbulance(bookingData) {
    try {
        const result = await apiCall('/api/emergency/book-ambulance', 'POST', bookingData);
        showNotification('Ambulance booked successfully', 'success');
        return result;
    } catch (error) {
        console.error('Error booking ambulance:', error);
    }
}

async function getNearbyHospitals(latitude, longitude, radius = 5000) {
    try {
        const result = await apiCall(
            `/api/emergency/nearby-hospitals?latitude=${latitude}&longitude=${longitude}&radius=${radius}`
        );
        return result.hospitals;
    } catch (error) {
        console.error('Error fetching hospitals:', error);
    }
}

// Insurance Functions
async function estimateCost(diagnosisData, insuranceProvider, additionalTests = []) {
    try {
        const data = {
            diagnosis_data: diagnosisData,
            insurance_provider: insuranceProvider,
            additional_tests: additionalTests
        };

        const result = await apiCall('/api/insurance/estimate', 'POST', data);
        return result.estimation;
    } catch (error) {
        console.error('Error estimating cost:', error);
    }
}

async function getInsuranceProviders() {
    try {
        const result = await apiCall('/api/insurance/providers');
        return result.providers;
    } catch (error) {
        console.error('Error fetching providers:', error);
    }
}

// Geolocation
function getCurrentLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error('Geolocation not supported'));
            return;
        }

        navigator.geolocation.getCurrentPosition(
            position => {
                resolve({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy
                });
            },
            error => {
                reject(error);
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0
            }
        );
    });
}

// Utility Functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

function formatDate(date) {
    return new Date(date).toLocaleDateString(state.currentLanguage);
}

// Export functions for use in other files
if (typeof window !== 'undefined') {
    window.medclinic = {
        toggleTheme,
        changeLanguage,
        t,
        apiCall,
        showNotification,
        showLoading,
        hideLoading,
        validateForm,
        createPatient,
        getPatient,
        analyzeSymptoms,
        uploadMedicalImage,
        bookAmbulance,
        getNearbyHospitals,
        estimateCost,
        getInsuranceProviders,
        getCurrentLocation,
        formatCurrency,
        formatDate,
        state
    };
}
