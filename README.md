# MedClinic AI - AI-Powered Medical Diagnosis System

An intelligent medical diagnosis assistant powered by Google's Gemini 2.0 Flash AI, designed for patient self-assessment with comprehensive features including voice input, multi-language support, emergency services, and insurance estimation.

## 🌟 Features

### Core Functionality
- **AI-Powered Diagnosis**: Advanced symptom analysis using Gemini 2.0 Flash
- **Voice Input/Output**: Speech-to-text for symptom input and text-to-speech for results
- **Multi-Language Support**: English, Hindi, Tamil, Telugu, and Spanish
- **Medical Image Upload**: Support for X-rays and CT scans
- **Dark/Light Theme**: Beautiful, modern UI with theme switching

### Emergency Services
- **Ambulance Booking**: Quick emergency ambulance booking system
- **Nearby Hospitals**: Find hospitals near you using Maptiler API
- **Emergency Hotline**: Direct access to emergency services

### Insurance & Costs
- **Cost Estimation**: Estimate treatment costs based on diagnosis
- **Insurance Coverage**: Check coverage with major Indian insurance providers
- **Provider Comparison**: Compare different insurance plans

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- MongoDB Atlas account (or local MongoDB)
- Gemini API key
- Maptiler API key

### Installation

1. **Clone or navigate to the project directory**
```bash
cd "c:\Users\mhirt\OneDrive\Documents\vs code\medclinic-ai"
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Environment Setup**
The `.env` file is already configured with your API keys:
- MongoDB URI
- Gemini 2.0 Flash API Key
- Maptiler API Key

4. **Run the Application**
```bash
python app.py
```

5. **Access the Application**
Open your browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
medclinic-ai/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── database.py            # MongoDB connection manager
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
│
├── models/                # Database models
│   ├── patient.py
│   ├── diagnosis.py
│   ├── medical_image.py
│   └── ambulance_booking.py
│
├── services/              # Business logic services
│   ├── gemini_service.py  # AI diagnosis service
│   ├── maptiler_service.py  # Maps and hospitals
│   └── insurance_service.py
│
├── routes/                # API endpoints
│   ├── patient_routes.py
│   ├── diagnosis_routes.py
│   ├── emergency_routes.py
│   └── insurance_routes.py
│
└── static/                # Frontend files
    ├── index.html         # Landing page
    ├── dashboard.html     # User dashboard
    ├── diagnosis.html     # Symptom analysis
    ├── emergency.html     # Emergency services
    ├── insurance.html     # Insurance estimation
    │
    ├── css/
    │   ├── styles.css     # Main styles
    │   └── components.css # Component styles
    │
    └── js/
        ├── main.js        # Core functionality
        ├── voice.js       # Voice features
        └── translations.js # Multi-language
```

## 🎨 Features in Detail

### 1. AI Diagnosis
- Describe symptoms via text or voice
- Upload medical images (X-rays, CT scans)
- Get AI-powered analysis with confidence scores
- Receive recommended tests and specialists
- Critical condition alerts

### 2. Voice Features
- **Voice-to-Text**: Speak your symptoms naturally
- **Text-to-Speech**: Listen to diagnosis results
- **Multi-Language**: Works in all supported languages
- Uses Web Speech API (requires HTTPS in production)

### 3. Emergency Services
- One-click ambulance booking
- Real-time location tracking
- Find nearby hospitals with distance
- Emergency hotline (108)
- Hospital ratings and contact information

### 4. Insurance Estimation
- Select from major Indian insurance providers
- Estimate treatment costs
- See insurance coverage breakdown
- Compare patient payment vs coverage
- Detailed cost breakdown

### 5. Multi-Language Support
- English (en)
- Hindi (hi)
- Tamil (ta)
- Telugu (te)
- Spanish (es)

## 🔧 API Endpoints

### Patient Management
- `POST /api/patient/create` - Create patient profile
- `GET /api/patient/<id>` - Get patient details
- `PUT /api/patient/<id>` - Update patient profile

### Diagnosis
- `POST /api/diagnosis/analyze` - Analyze symptoms
- `GET /api/diagnosis/history/<patient_id>` - Get diagnosis history
- `POST /api/diagnosis/upload-image` - Upload medical images

### Emergency
- `POST /api/emergency/book-ambulance` - Book ambulance
- `GET /api/emergency/nearby-hospitals` - Find nearby hospitals
- `GET /api/emergency/ambulance-status/<id>` - Track ambulance

### Insurance
- `POST /api/insurance/estimate` - Estimate costs
- `POST /api/insurance/check-coverage` - Check coverage
- `GET /api/insurance/providers` - List providers

## 🎯 Usage Guide

### For Patients

1. **Start Diagnosis**
   - Go to Diagnosis page
   - Describe symptoms (text or voice)
   - Upload medical images if available
   - Click "Analyze Symptoms"
   - Review AI-generated results

2. **Emergency Situation**
   - Go to Emergency page
   - Click "Book Ambulance" for immediate help
   - Or find nearby hospitals
   - Call emergency hotline (108)

3. **Check Costs**
   - Go to Insurance page
   - Select your insurance provider
   - Enter diagnosis/condition
   - Select required tests
   - Get cost estimation

## ⚠️ Important Notes

### Disclaimer
This is a **prototype application** for educational and demonstration purposes. It should NOT be used as a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare professionals for medical concerns.

### HIPAA Compliance
For production use with real patient data, additional security measures are required:
- End-to-end encryption
- Comprehensive audit logging
- Role-based access controls
- Data anonymization
- HIPAA compliance certifications

### Browser Requirements
- Modern browser with JavaScript enabled
- Microphone access for voice features
- Location services for hospital finder
- HTTPS required for voice features in production

## 🛠️ Technologies Used

### Backend
- **Flask**: Python web framework
- **MongoDB Atlas**: Cloud database
- **Gemini 2.0 Flash**: Google's AI model
- **Maptiler API**: Geocoding and map services

### Frontend
- **HTML5/CSS3**: Modern web standards
- **Vanilla JavaScript**: No framework dependencies
- **Web Speech API**: Voice features
- **Responsive Design**: Mobile-friendly

## 📝 License

This project is for educational purposes. Please ensure compliance with healthcare regulations and data privacy laws before deploying in production.

## 🤝 Support

For issues or questions:
1. Check the console for error messages
2. Verify all API keys are correctly configured
3. Ensure MongoDB connection is active
4. Check browser console for frontend errors

## 🌐 Deployment Notes

For production deployment:
1. Use HTTPS (required for voice features)
2. Set up proper environment variables
3. Configure CORS for your domain
4. Implement rate limiting
5. Add comprehensive error handling
6. Set up monitoring and logging
7. Ensure HIPAA compliance if handling real patient data

---

**Built with ❤️ using Flask, Gemini AI, and modern web technologies**
