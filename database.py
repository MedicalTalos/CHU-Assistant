import sqlite3
import json
from datetime import datetime
import pandas as pd

def init_database():
    """Initialize all database tables."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Medical cases table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medical_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            patient_age INTEGER NOT NULL,
            patient_gender TEXT NOT NULL,
            admission_date TEXT NOT NULL,
            death_date TEXT NOT NULL,
            service TEXT NOT NULL,
            comorbidities TEXT,
            clinical_presentation TEXT NOT NULL,
            symptoms TEXT NOT NULL,
            current_diagnosis TEXT,
            ai_prediction TEXT,
            final_icd_code TEXT NOT NULL,
            final_diagnosis TEXT NOT NULL,
            doctor_notes TEXT,
            confidence_score REAL,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # ICD codes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS icd_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            icd_code TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            keywords TEXT,
            risk_factors TEXT,
            severity_score INTEGER DEFAULT 1,
            frequency_weight REAL DEFAULT 1.0,
            created_at TEXT NOT NULL
        )
    ''')
    
    # Learning feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS learning_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id INTEGER NOT NULL,
            predicted_code TEXT NOT NULL,
            actual_code TEXT NOT NULL,
            doctor_rating INTEGER,
            feedback_notes TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (case_id) REFERENCES medical_cases (id)
        )
    ''')
    
    # Medical statistics view
    cursor.execute('''
        CREATE VIEW IF NOT EXISTS case_statistics AS
        SELECT 
            service,
            final_icd_code,
            final_diagnosis,
            COUNT(*) as case_count,
            AVG(confidence_score) as avg_confidence,
            AVG(patient_age) as avg_age,
            DATE(created_at) as case_date
        FROM medical_cases
        GROUP BY service, final_icd_code, DATE(created_at)
    ''')
    
    conn.commit()
    
    # Initialize ICD codes if empty
    cursor.execute('SELECT COUNT(*) FROM icd_codes')
    if cursor.fetchone()[0] == 0:
        initialize_icd_codes(cursor)
        conn.commit()
    
    conn.close()

def initialize_icd_codes(cursor):
    """Initialize the database with critical ICD-10 codes for CHU Constantine."""
    
    critical_icd_codes = [
        # Cardiovascular causes
        {
            'icd_code': 'I46.9',
            'description': 'Arrêt cardiaque, sans précision',
            'category': 'Cardiovasculaire',
            'keywords': ['arrêt cardiaque', 'arrêt cardio-respiratoire', 'asystolie', 'fibrillation ventriculaire'],
            'risk_factors': ['âge avancé', 'cardiopathie', 'choc', 'hypoxie'],
            'severity_score': 5,
            'frequency_weight': 3.0
        },
        {
            'icd_code': 'I21.9',
            'description': 'Infarctus aigu du myocarde, sans précision',
            'category': 'Cardiovasculaire',
            'keywords': ['infarctus', 'IDM', 'nécrose myocardique', 'syndrome coronarien'],
            'risk_factors': ['diabète', 'HTA', 'tabac', 'dyslipidémie', 'âge'],
            'severity_score': 4,
            'frequency_weight': 2.5
        },
        {
            'icd_code': 'I50.9',
            'description': 'Insuffisance cardiaque, sans précision',
            'category': 'Cardiovasculaire',
            'keywords': ['insuffisance cardiaque', 'décompensation cardiaque', 'OAP', 'dyspnée'],
            'risk_factors': ['cardiopathie', 'HTA', 'valvulopathie', 'âge avancé'],
            'severity_score': 4,
            'frequency_weight': 2.0
        },
        
        # Respiratory causes
        {
            'icd_code': 'J44.1',
            'description': 'Maladie pulmonaire obstructive chronique avec exacerbation aiguë',
            'category': 'Respiratoire',
            'keywords': ['BPCO', 'exacerbation', 'décompensation respiratoire', 'insuffisance respiratoire'],
            'risk_factors': ['tabac', 'âge avancé', 'pollution', 'infections'],
            'severity_score': 4,
            'frequency_weight': 2.0
        },
        {
            'icd_code': 'J18.9',
            'description': 'Pneumonie, sans précision',
            'category': 'Respiratoire',
            'keywords': ['pneumonie', 'pneumopathie', 'infection pulmonaire', 'foyer infectieux'],
            'risk_factors': ['âge avancé', 'immunodépression', 'comorbidités', 'hospitalisation'],
            'severity_score': 3,
            'frequency_weight': 2.5
        },
        {
            'icd_code': 'J96.9',
            'description': 'Insuffisance respiratoire, sans précision',
            'category': 'Respiratoire',
            'keywords': ['insuffisance respiratoire', 'détresse respiratoire', 'hypoxie', 'hypercapnie'],
            'risk_factors': ['pathologie pulmonaire', 'sédation', 'neuromusculaire'],
            'severity_score': 4,
            'frequency_weight': 2.0
        },
        
        # Infectious causes
        {
            'icd_code': 'A41.9',
            'description': 'Septicémie, sans précision',
            'category': 'Infectieux',
            'keywords': ['sepsis', 'septicémie', 'choc septique', 'infection généralisée'],
            'risk_factors': ['immunodépression', 'hospitalisation', 'dispositifs invasifs', 'âge'],
            'severity_score': 5,
            'frequency_weight': 2.5
        },
        {
            'icd_code': 'R57.0',
            'description': 'Choc cardiogénique',
            'category': 'Cardiovasculaire',
            'keywords': ['choc cardiogénique', 'défaillance cardiaque', 'hypotension'],
            'risk_factors': ['infarctus', 'cardiopathie', 'arythmie'],
            'severity_score': 5,
            'frequency_weight': 1.5
        },
        
        # Neurological causes
        {
            'icd_code': 'I64',
            'description': 'Accident vasculaire cérébral, non précisé comme étant hémorragique ou par infarctus',
            'category': 'Neurologique',
            'keywords': ['AVC', 'accident vasculaire cérébral', 'hémiplégie', 'troubles neurologiques'],
            'risk_factors': ['HTA', 'diabète', 'fibrillation auriculaire', 'âge'],
            'severity_score': 4,
            'frequency_weight': 2.0
        },
        {
            'icd_code': 'G93.1',
            'description': 'Lésion cérébrale anoxique, non classée ailleurs',
            'category': 'Neurologique',
            'keywords': ['anoxie cérébrale', 'hypoxie', 'arrêt cardiaque', 'coma'],
            'risk_factors': ['arrêt cardiaque', 'asphyxie', 'noyade', 'intoxication'],
            'severity_score': 5,
            'frequency_weight': 1.0
        },
        
        # Renal causes
        {
            'icd_code': 'N17.9',
            'description': 'Insuffisance rénale aiguë, sans précision',
            'category': 'Rénal',
            'keywords': ['insuffisance rénale aiguë', 'IRA', 'anurie', 'créatinine élevée'],
            'risk_factors': ['déshydratation', 'néphrotoxiques', 'choc', 'sepsis'],
            'severity_score': 4,
            'frequency_weight': 1.5
        },
        {
            'icd_code': 'N18.6',
            'description': 'Maladie rénale chronique, stade 5',
            'category': 'Rénal',
            'keywords': ['insuffisance rénale chronique', 'IRC', 'dialyse', 'urémie'],
            'risk_factors': ['diabète', 'HTA', 'polykystose', 'âge'],
            'severity_score': 4,
            'frequency_weight': 1.0
        },
        
        # Hepatic causes
        {
            'icd_code': 'K72.9',
            'description': 'Insuffisance hépatique, sans précision',
            'category': 'Hépatique',
            'keywords': ['insuffisance hépatique', 'encéphalopathie hépatique', 'cirrhose décompensée'],
            'risk_factors': ['cirrhose', 'hépatite', 'alcoolisme', 'médicaments'],
            'severity_score': 4,
            'frequency_weight': 1.0
        },
        
        # Cancer causes
        {
            'icd_code': 'C78.9',
            'description': 'Tumeur maligne secondaire de siège non précisé',
            'category': 'Oncologique',
            'keywords': ['métastases', 'cancer généralisé', 'carcinose', 'tumeur maligne'],
            'risk_factors': ['cancer primitif', 'âge', 'immunodépression'],
            'severity_score': 5,
            'frequency_weight': 1.5
        },
        
        # Metabolic causes
        {
            'icd_code': 'E87.1',
            'description': 'Hypo-osmolalité et hyponatrémie',
            'category': 'Métabolique',
            'keywords': ['hyponatrémie', 'troubles hydroélectrolytiques', 'confusion'],
            'risk_factors': ['diurétiques', 'SIADH', 'insuffisance cardiaque'],
            'severity_score': 3,
            'frequency_weight': 1.0
        },
        
        # Surgical complications
        {
            'icd_code': 'T81.9',
            'description': 'Complication non précisée consécutive à un acte à visée diagnostique et thérapeutique',
            'category': 'Chirurgical',
            'keywords': ['complication chirurgicale', 'complication post-opératoire'],
            'risk_factors': ['chirurgie majeure', 'âge', 'comorbidités'],
            'severity_score': 3,
            'frequency_weight': 1.0
        }
    ]
    
    for code_data in critical_icd_codes:
        cursor.execute('''
            INSERT INTO icd_codes 
            (icd_code, description, category, keywords, risk_factors, severity_score, frequency_weight, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            code_data['icd_code'],
            code_data['description'],
            code_data['category'],
            json.dumps(code_data['keywords']),
            json.dumps(code_data['risk_factors']),
            code_data['severity_score'],
            code_data['frequency_weight'],
            datetime.now().isoformat()
        ))

def log_medical_case(case_data):
    """Log a new medical case to the database."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO medical_cases (
                user_id, patient_age, patient_gender, admission_date, death_date,
                service, comorbidities, clinical_presentation, symptoms, current_diagnosis,
                ai_prediction, final_icd_code, final_diagnosis, doctor_notes,
                confidence_score, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            case_data['user_id'],
            case_data['patient_age'],
            case_data['patient_gender'],
            case_data['admission_date'],
            case_data['death_date'],
            case_data['service'],
            case_data.get('comorbidities'),
            case_data['clinical_presentation'],
            case_data['symptoms'],
            case_data.get('current_diagnosis'),
            case_data.get('ai_prediction'),
            case_data['final_icd_code'],
            case_data['final_diagnosis'],
            case_data.get('doctor_notes'),
            case_data.get('confidence_score', 1.0),
            case_data['created_at']
        ))
        
        case_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return case_id
    except Exception as e:
        conn.close()
        print(f"Error logging medical case: {e}")
        return None

def get_statistics():
    """Get comprehensive medical statistics."""
    conn = sqlite3.connect('medical_app.db')
    
    # Basic statistics
    stats = {}
    
    # Total cases
    stats['total_cases'] = pd.read_sql_query(
        'SELECT COUNT(*) as count FROM medical_cases', conn
    ).iloc[0]['count']
    
    # Cases by service
    stats['cases_by_service'] = pd.read_sql_query('''
        SELECT service, COUNT(*) as count
        FROM medical_cases
        GROUP BY service
        ORDER BY count DESC
    ''', conn)
    
    # Cases by ICD code
    stats['cases_by_icd'] = pd.read_sql_query('''
        SELECT final_icd_code, final_diagnosis, COUNT(*) as count
        FROM medical_cases
        GROUP BY final_icd_code, final_diagnosis
        ORDER BY count DESC
        LIMIT 10
    ''', conn)
    
    # Monthly trend
    stats['monthly_trend'] = pd.read_sql_query('''
        SELECT 
            strftime('%Y-%m', created_at) as month,
            COUNT(*) as count
        FROM medical_cases
        GROUP BY strftime('%Y-%m', created_at)
        ORDER BY month
    ''', conn)
    
    # Average confidence by service
    stats['confidence_by_service'] = pd.read_sql_query('''
        SELECT 
            service,
            AVG(confidence_score) as avg_confidence,
            COUNT(*) as count
        FROM medical_cases
        WHERE confidence_score IS NOT NULL
        GROUP BY service
    ''', conn)
    
    conn.close()
    return stats

def get_user_cases(user_id):
    """Get all cases for a specific user."""
    conn = sqlite3.connect('medical_app.db')
    
    cases = pd.read_sql_query('''
        SELECT * FROM medical_cases
        WHERE user_id = ?
        ORDER BY created_at DESC
    ''', conn, params=[user_id])
    
    conn.close()
    return cases.to_dict('records') if not cases.empty else []

def add_learning_feedback(case_id, predicted_code, actual_code, doctor_rating, feedback_notes):
    """Add learning feedback to improve AI predictions."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO learning_feedback 
            (case_id, predicted_code, actual_code, doctor_rating, feedback_notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (case_id, predicted_code, actual_code, doctor_rating, feedback_notes, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.close()
        print(f"Error adding learning feedback: {e}")
        return False
