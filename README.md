# MediVault - Secure Medical Records Management System

MediVault is a full-stack web application that provides a secure platform for doctors to upload medical reports and patients to access their health records. Built with React (Vite) frontend and Flask backend.

## Features

### For Doctors
- Secure account registration with medical license verification
- Upload PDF medical reports for patients
- View all uploaded reports with patient information
- Download previously uploaded reports
- Patient management dashboard

### For Patients
- Simple account registration
- View all medical reports from doctors
- Download medical reports as PDF files
- Search and filter reports by title, description, or doctor
- Sort reports by date, title, or doctor name

### Security Features
- JWT-based authentication
- Role-based access control (Doctor/Patient)
- Secure file upload with validation
- Encrypted password storage
- Audit logging for user actions

## Technology Stack

### Frontend
- **React 18** with Vite for fast development
- **React Router** for navigation
- **Bootstrap 5** with React Bootstrap for UI components
- **Axios** for API communication
- **React Toastify** for notifications
- **Lucide React** for icons

### Backend
- **Flask** web framework
- **SQLAlchemy** ORM for database operations
- **Flask-JWT-Extended** for authentication
- **Flask-CORS** for cross-origin requests
- **SQLite** database (configurable to PostgreSQL/MySQL)
- **Werkzeug** for password hashing and file handling

## Quick Start

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn package manager

### Option 1: Automated Setup (Recommended)

1. **Clone or download the repository**
   \`\`\`bash
   git clone <repository-url>
   cd medivault
   \`\`\`

2. **Run the setup script**
   \`\`\`bash
   chmod +x run_local.sh
   ./run_local.sh setup
   \`\`\`

3. **Start the application**
   \`\`\`bash
   ./run_local.sh start
   \`\`\`

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

### Option 2: Manual Setup

#### Backend Setup

1. **Navigate to backend directory**
   \`\`\`bash
   cd backend
   \`\`\`

2. **Create virtual environment**
   \`\`\`bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   \`\`\`

3. **Install dependencies**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

4. **Setup environment variables**
   \`\`\`bash
   cp .env.example .env
   # Edit .env file with your configuration
   \`\`\`

5. **Initialize database**
   \`\`\`bash
   python manage.py create_db
   python manage.py seed_data
   \`\`\`

6. **Start backend server**
   \`\`\`bash
   python app.py
   \`\`\`

#### Frontend Setup

1. **Navigate to frontend directory**
   \`\`\`bash
   cd frontend
   \`\`\`

2. **Install dependencies**
   \`\`\`bash
   npm install
   \`\`\`

3. **Setup environment variables**
   \`\`\`bash
   cp .env.example .env
   # Edit .env file if needed
   \`\`\`

4. **Start development server**
   \`\`\`bash
   npm run dev
   \`\`\`

## Demo Accounts

After running the seed data script, you can use these demo accounts:

### Doctor Account
- **Email:** doctor@medivault.com
- **Password:** doctor123
- **License:** MD123456

### Patient Account
- **Email:** patient@medivault.com
- **Password:** patient123

## Project Structure

\`\`\`
medivault/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── models.py              # Database models
│   ├── manage.py              # Database management script
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example          # Environment variables template
│   └── utils/
│       ├── file_handler.py   # File upload/download utilities
│       └── security.py       # Security utilities
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   ├── contexts/        # React contexts
│   │   └── main.jsx         # Application entry point
│   ├── package.json         # Node.js dependencies
│   ├── vite.config.js       # Vite configuration
│   └── .env.example         # Environment variables template
├── run_local.sh             # Local development script
└── README.md               # This file
\`\`\`

## API Endpoints

### Authentication
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `GET /api/profile` - Get user profile

### Reports Management
- `GET /api/reports` - Get user's reports
- `POST /api/reports/upload` - Upload new report (doctors only)
- `GET /api/reports/<id>/download` - Download report

### Patient Management
- `GET /api/patients` - Get all patients (doctors only)

## Configuration

### Backend Environment Variables (.env)
\`\`\`env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
DATABASE_URL=sqlite:///medivault.db
FLASK_ENV=development
\`\`\`

### Frontend Environment Variables (.env)
\`\`\`env
VITE_API_BASE_URL=http://localhost:5000/api
VITE_APP_NAME=MediVault
\`\`\`

## Database Management

### Create Database Tables
\`\`\`bash
python manage.py create_db
\`\`\`

### Seed Sample Data
\`\`\`bash
python manage.py seed_data
\`\`\`

### Reset Database (WARNING: Deletes all data)
\`\`\`bash
python manage.py reset_db
\`\`\`

## File Upload Specifications

- **Allowed file types:** PDF only
- **Maximum file size:** 16MB
- **Storage location:** `backend/uploads/` directory
- **File naming:** UUID-based secure naming
- **Validation:** File type and size validation on both frontend and backend

## Security Considerations

### Implemented Security Measures
- Password hashing using Werkzeug
- JWT token-based authentication
- Role-based access control
- File upload validation and secure storage
- CORS protection
- SQL injection prevention through SQLAlchemy ORM

### Production Deployment Recommendations
- Use PostgreSQL or MySQL instead of SQLite
- Set strong SECRET_KEY and JWT_SECRET_KEY
- Enable HTTPS/SSL
- Use environment variables for sensitive configuration
- Implement rate limiting
- Set up proper file storage (AWS S3, etc.)
- Enable database backups
- Use a reverse proxy (nginx)

## Development

### Running Tests
\`\`\`bash
# Backend tests (if implemented)
cd backend
python -m pytest

# Frontend tests (if implemented)
cd frontend
npm test
\`\`\`

### Building for Production
\`\`\`bash
# Build frontend
cd frontend
npm run build

# The built files will be in frontend/dist/
\`\`\`

## Troubleshooting

### Common Issues

1. **Port already in use**
   - Change ports in the configuration files
   - Kill existing processes using the ports

2. **Database connection errors**
   - Ensure database file permissions are correct
   - Check DATABASE_URL in .env file

3. **File upload errors**
   - Verify uploads directory exists and is writable
   - Check file size limits in configuration

4. **CORS errors**
   - Ensure frontend and backend URLs are correctly configured
   - Check CORS settings in Flask app

### Getting Help

If you encounter issues:
1. Check the console logs for error messages
2. Verify all dependencies are installed correctly
3. Ensure environment variables are set properly
4. Check file permissions for uploads directory

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Changelog

### Version 1.0.0
- Initial release
- Doctor and patient registration/login
- PDF report upload and download
- Role-based dashboards
- Search and filter functionality
- Responsive design with Bootstrap
