from flask import Flask, send_from_directory
from flask_cors import CORS
from config import Config
from database import db_manager
import logging
import os

# Import routes
from routes.patient_routes import patient_bp
from routes.diagnosis_routes import diagnosis_bp
from routes.emergency_routes import emergency_bp
from routes.insurance_routes import insurance_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__, static_folder='static')
app.config.from_object(Config)

# Enable CORS
CORS(app)

# Initialize database connection
try:
    db_manager.connect()
    logger.info("Database connected successfully")
except Exception as e:
    logger.error(f"Failed to connect to database: {str(e)}")

# Register blueprints
app.register_blueprint(patient_bp, url_prefix='/api/patient')
app.register_blueprint(diagnosis_bp, url_prefix='/api/diagnosis')
app.register_blueprint(emergency_bp, url_prefix='/api/emergency')
app.register_blueprint(insurance_bp, url_prefix='/api/insurance')

# Serve static files
@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    if os.path.exists(os.path.join('static', path)):
        return send_from_directory('static', path)
    return send_from_directory('static', 'index.html')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return {'success': False, 'error': 'Resource not found'}, 404

@app.errorhandler(500)
def internal_error(error):
    return {'success': False, 'error': 'Internal server error'}, 500

# Health check endpoint
@app.route('/health')
def health_check():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'database': 'connected' if db_manager._db else 'disconnected'
    }

if __name__ == '__main__':
    # Create upload directory
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    
    logger.info(f"Starting server on {Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
