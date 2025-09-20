## app.py (FINAL DEBUGGING VERSION - WITH /patients route)

from flask import Flask, request, jsonify, send_file, Blueprint
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime, timedelta
import uuid
import traceback

# --- App Initialization & Config ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medivault.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')

# --- Extensions & Blueprint ---
db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app, origins=["http://10.69.230.191:3000"], supports_credentials=True)
api = Blueprint('api', __name__, url_prefix='/api')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- DEBUG: Modified JWT Error Handler ---
@jwt.invalid_token_loader
def invalid_token_callback(error):
    print("!!! DEBUG: INVALID TOKEN LOADER WAS TRIGGERED !!!")
    print(f"Error: {error}")
    return jsonify({
        'error': 'FATAL: The token was considered invalid by the server.',
        'message': 'This is the source of the 422 error.'
    }), 422

# --- Models (Unchanged) ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)
    license_number = db.Column(db.String(50), nullable=True)

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    doctor = db.relationship('User', foreign_keys=[doctor_id])
    patient = db.relationship('User', foreign_keys=[patient_id])


# New version - allows PDF and common image types
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'first_name', 'last_name', 'user_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Validate user type
        if data['user_type'] not in ['doctor', 'patient']:
            return jsonify({'error': 'Invalid user type'}), 400
        
        # For doctors, license number is required
        if data['user_type'] == 'doctor' and not data.get('license_number'):
            return jsonify({'error': 'License number is required for doctors'}), 400
        
        # Create new user
        user = User(
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            first_name=data['first_name'],
            last_name=data['last_name'],
            user_type=data['user_type'],
            license_number=data.get('license_number') if data['user_type'] == 'doctor' else None
        )
        
        db.session.add(user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'user_type': user.user_type,
                'license_number': user.license_number
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
# --- API Routes ---
@api.route('/login', methods=['POST'])
def login():
    print("\n--- DEBUG: Attempting /api/login ---")
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password_hash, data['password']):
        print("DEBUG: Login failed - Invalid credentials.")
        return jsonify({'error': 'Invalid email or password'}), 401
    
    access_token = create_access_token(identity=str(user.id))
    print(f"DEBUG: Login successful for user ID {user.id}. Token created.")
    return jsonify(access_token=access_token, user={'id': user.id, 'email': user.email, 'first_name': user.first_name, 'last_name': user.last_name, 'user_type': user.user_type}), 200

@api.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    print("\n--- DEBUG: Attempting /api/profile ---")
    try:
        user_id = get_jwt_identity()
        print(f"DEBUG: Token is valid. Identity found: {user_id}")
        user = User.query.get(user_id)
        if not user:
            print(f"DEBUG: User with ID {user_id} not found in database.")
            return jsonify({'error': 'User not found'}), 404
        print("DEBUG: Profile fetch successful.")
        return jsonify(user={'id': user.id, 'email': user.email, 'first_name': user.first_name, 'last_name': user.last_name, 'user_type': user.user_type, 'license_number': user.license_number}), 200
    except Exception as e:
        print(f"!!! DEBUG: UNEXPECTED ERROR IN /profile !!!\n{traceback.format_exc()}")
        return jsonify({'error': 'Server error in profile route'}), 500

@api.route('/patients', methods=['GET'])
@jwt_required()
def get_patients():
    print("\n--- DEBUG: Attempting /api/patients ---")
    try:
        user_id = get_jwt_identity()
        print(f"DEBUG: Token is valid. Identity found: {user_id}")
        user = User.query.get(user_id)

        if not user or user.user_type != 'doctor':
            print(f"DEBUG: Access denied. User ID {user_id} is not a doctor.")
            return jsonify({'error': 'Access denied. Doctors only.'}), 403
        
        print("DEBUG: User is a doctor. Fetching all patients...")
        patients = User.query.filter_by(user_type='patient').all()
        print(f"DEBUG: Found {len(patients)} patients.")
        return jsonify(patients=[{'id': p.id, 'email': p.email, 'first_name': p.first_name, 'last_name': p.last_name} for p in patients]), 200
    except Exception as e:
        print(f"!!! DEBUG: UNEXPECTED ERROR IN /patients !!!\n{traceback.format_exc()}")
        return jsonify({'error': 'Server error in patients route'}), 500
    
# In app.py, add this function:

@api.route('/reports/upload', methods=['POST'])
@jwt_required()
def upload_report():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.user_type != 'doctor':
            return jsonify({'error': 'Access denied. Doctors only.'}), 403
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file part in the request'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected for upload'}), 400

        title = request.form.get('title')
        patient_id = request.form.get('patient_id')
        if not title or not patient_id:
            return jsonify({'error': 'Title and patient ID are required'}), 400

        patient = User.query.filter_by(id=patient_id, user_type='patient').first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
            
        filename = str(uuid.uuid4()) + secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        report = Report(
            filename=filename,
            original_filename=file.filename,
            file_path=file_path,
            title=title,
            description=request.form.get('description', ''),
            doctor_id=user_id,
            patient_id=patient_id
        )
        
        db.session.add(report)
        db.session.commit()
        
        return jsonify({'message': 'Report uploaded successfully'}), 201
        
    except Exception as e:
        # For debugging, print the full error to the terminal
        print(f"An error occurred during upload: {e}")
        return jsonify({'error': 'An internal server error occurred'}), 500
    
@api.route('/reports', methods=['GET'])
@jwt_required()
def get_reports():
    print("\n--- DEBUG: Attempting /api/reports ---")
    try:
        user_id = get_jwt_identity()
        print(f"DEBUG: Token is valid. Identity found: {user_id}")
        user = User.query.get(user_id)
        
        if not user:
            print(f"DEBUG: User with ID {user_id} not found in database.")
            return jsonify({'error': 'User not found'}), 404
        
        print(f"DEBUG: User role is '{user.user_type}'. Fetching reports...")
        if user.user_type == 'doctor':
            reports = Report.query.filter_by(doctor_id=user_id).order_by(Report.uploaded_at.desc()).all()
        else:
            reports = Report.query.filter_by(patient_id=user_id).order_by(Report.uploaded_at.desc()).all()
        
        print(f"DEBUG: Found {len(reports)} reports. Serializing...")
        reports_data = [{'id': r.id, 'title': r.title, 'description': r.description, 'original_filename': r.original_filename, 'uploaded_at': r.uploaded_at.isoformat(), 'doctor_name': f"{r.doctor.first_name} {r.doctor.last_name}", 'patient_name': f"{r.patient.first_name} {r.patient.last_name}"} for r in reports]
        print("DEBUG: Reports serialized successfully. Sending response.")
        return jsonify({'reports': reports_data}), 200

    except Exception as e:
        print(f"!!! DEBUG: UNEXPECTED ERROR IN /reports !!!\n{traceback.format_exc()}")
        return jsonify({'error': 'A critical server error occurred while fetching reports.'}), 500

# In app.py, replace the old function with this one:

# In app.py, add this new function below the download_report function

@api.route('/reports/<int:report_id>/view', methods=['GET'])
@jwt_required()
def view_report(report_id):
    try:
        user_id_str = get_jwt_identity()
        user_id = int(user_id_str)
        user = User.query.get(user_id)
        report = Report.query.get(report_id)

        if not report:
            return jsonify({'error': 'Report not found'}), 404

        # Check permissions (same logic as download)
        if (user.user_type == 'patient' and report.patient_id != user_id) or \
           (user.user_type == 'doctor' and report.doctor_id != user_id):
            return jsonify({'error': 'Access denied'}), 403

        if not os.path.exists(report.file_path):
            return jsonify({'error': 'File not found on server'}), 404
        
        # This sends the file to be displayed in the browser instead of downloaded
        return send_file(
            report.file_path,
            as_attachment=False, 
            download_name=report.original_filename,
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
# --- Register Blueprint and Run App ---
app.register_blueprint(api)
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)