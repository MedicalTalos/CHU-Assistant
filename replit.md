# CHU Constantine Medical AI Assistant

## Overview

This is a medical web application designed to standardize causes of death using AI-powered diagnosis prediction and ICD-10/ICD-11 coding. The system serves healthcare professionals at CHU Constantine hospital by providing intelligent assistance in medical case documentation and death cause classification. The application combines machine learning predictions with structured medical coding to improve diagnostic accuracy and standardization.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit Framework**: Web-based user interface providing real-time interaction
- **Multi-language Support**: French and Arabic language support with dynamic translation system
- **Responsive Layout**: Wide layout configuration with expandable sidebar navigation
- **Session Management**: Stateful user sessions with authentication tracking

### Backend Architecture
- **Modular Design**: Separated concerns across multiple Python modules (auth, database, ai_models, etc.)
- **SQLite Database**: Local file-based database for persistence without external dependencies
- **Authentication System**: Role-based access control with session management and account lockout protection
- **AI Integration**: OpenAI GPT-4o-mini integration for medical diagnosis prediction

### Data Storage Solutions
- **SQLite Database**: Primary storage for users, medical cases, and ICD codes
- **JSON Serialization**: Complex data structures stored as JSON within database fields
- **File-based Sessions**: Streamlit's built-in session state management
- **Local File Storage**: Database file stored locally in the application directory

### Authentication and Authorization
- **Bcrypt Password Hashing**: Secure password storage with salt
- **Role-based Access**: Administrator and medical professional roles
- **Account Lockout**: Failed login attempt tracking with time-based lockouts
- **Session Expiration**: Automatic session timeout for security
- **Initial Admin Setup**: Secure first-time administrator account creation

### Medical Data Management
- **ICD Code System**: Structured medical coding with categories and severity scoring
- **Symptom Matching**: Keyword-based search and correlation system
- **Case Documentation**: Comprehensive medical case tracking with timestamps
- **Validation System**: Input validation for medical data integrity

## External Dependencies

### AI Services
- **OpenAI API**: GPT-4o-mini model for medical diagnosis prediction and analysis
- **API Key Management**: Environment variable-based API key configuration

### Python Libraries
- **Streamlit**: Web application framework and UI components
- **OpenAI**: Official OpenAI Python client for API integration
- **Pandas**: Data manipulation and analysis for medical statistics
- **Plotly**: Interactive data visualization for dashboard charts
- **Bcrypt**: Password hashing and security
- **SQLite3**: Database connectivity (built into Python)

### Development Environment
- **Replit Platform**: Cloud-based development and hosting environment
- **Python Runtime**: Python 3.x runtime environment
- **File System**: Local file storage for database and application data

### Planned Integrations
- **PDF Export**: Report generation capability for medical documentation
- **Extended AI Models**: Potential for additional AI model integration
- **Medical Code Databases**: Integration with official ICD-10/ICD-11 databases