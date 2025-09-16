import sqlite3
import json
import re
from typing import List, Dict, Optional

def get_icd_codes():
    """Retrieve all ICD codes from the database."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT icd_code, description, category, keywords, risk_factors, severity_score, frequency_weight
        FROM icd_codes
        ORDER BY category, severity_score DESC
    ''')
    
    codes = []
    for row in cursor.fetchall():
        code_data = {
            'icd_code': row[0],
            'description': row[1],
            'category': row[2],
            'keywords': json.loads(row[3]) if row[3] else [],
            'risk_factors': json.loads(row[4]) if row[4] else [],
            'severity_score': row[5],
            'frequency_weight': row[6]
        }
        codes.append(code_data)
    
    conn.close()
    return codes

def search_codes_by_symptoms(search_term: str) -> List[Dict]:
    """Search ICD codes based on symptoms or keywords."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    # Normalize search term
    search_term = search_term.lower().strip()
    
    # Search in description, keywords, and risk factors
    cursor.execute('''
        SELECT icd_code, description, category, keywords, risk_factors, severity_score
        FROM icd_codes
        WHERE 
            LOWER(description) LIKE ? OR
            LOWER(keywords) LIKE ? OR
            LOWER(risk_factors) LIKE ?
        ORDER BY severity_score DESC, frequency_weight DESC
    ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
    
    results = []
    for row in cursor.fetchall():
        # Calculate relevance score
        # Safely parse JSON data to prevent crashes
        try:
            keywords = json.loads(row[3]) if row[3] else []
        except (json.JSONDecodeError, TypeError):
            keywords = []
        
        try:
            risk_factors = json.loads(row[4]) if row[4] else []
        except (json.JSONDecodeError, TypeError):
            risk_factors = []
        
        relevance_score = calculate_relevance_score(search_term, {
            'description': row[1],
            'keywords': keywords,
            'risk_factors': risk_factors
        })
        
        if relevance_score > 0:
            results.append({
                'icd_code': row[0],
                'description': row[1],
                'category': row[2],
                'keywords': keywords,  # Use already parsed keywords
                'risk_factors': risk_factors,  # Use already parsed risk_factors
                'severity_score': row[5],
                'relevance_score': relevance_score
            })
    
    # Sort by relevance score
    results.sort(key=lambda x: x['relevance_score'], reverse=True)
    
    conn.close()
    return results

def calculate_relevance_score(search_term: str, code_data: Dict) -> float:
    """Calculate relevance score for a search term against ICD code data."""
    score = 0.0
    search_words = search_term.lower().split()
    
    # Check description (highest weight)
    description = code_data.get('description', '').lower()
    for word in search_words:
        if word in description:
            if len(word) > 3:  # Prefer longer, more specific words
                score += 3.0
            else:
                score += 1.0
    
    # Check keywords (medium weight)
    keywords = code_data.get('keywords', [])
    for keyword in keywords:
        keyword_lower = keyword.lower()
        for word in search_words:
            if word in keyword_lower:
                if word == keyword_lower:  # Exact match
                    score += 5.0
                else:
                    score += 2.0
    
    # Check risk factors (lower weight)
    risk_factors = code_data.get('risk_factors', [])
    for risk_factor in risk_factors:
        risk_factor_lower = risk_factor.lower()
        for word in search_words:
            if word in risk_factor_lower:
                score += 1.0
    
    return score

def get_code_details(icd_code: str) -> Optional[Dict]:
    """Get detailed information for a specific ICD code."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT icd_code, description, category, keywords, risk_factors, severity_score, frequency_weight
        FROM icd_codes
        WHERE icd_code = ?
    ''', (icd_code,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'icd_code': row[0],
            'description': row[1],
            'category': row[2],
            'keywords': json.loads(row[3]) if row[3] else [],
            'risk_factors': json.loads(row[4]) if row[4] else [],
            'severity_score': row[5],
            'frequency_weight': row[6]
        }
    
    return None

def match_symptoms_to_codes(symptoms_text: str, clinical_presentation: str, patient_data: Dict) -> List[Dict]:
    """
    Advanced symptom-to-ICD code matching using weighted scoring.
    """
    # Combine all text for analysis
    combined_text = f"{symptoms_text} {clinical_presentation}".lower()
    
    # Get all ICD codes
    all_codes = get_icd_codes()
    
    # Score each code
    scored_codes = []
    for code in all_codes:
        score = calculate_comprehensive_score(combined_text, code, patient_data)
        if score > 0:
            code['match_score'] = score
            scored_codes.append(code)
    
    # Sort by score
    scored_codes.sort(key=lambda x: x['match_score'], reverse=True)
    
    return scored_codes[:10]  # Return top 10 matches

def calculate_comprehensive_score(text: str, icd_code: Dict, patient_data: Dict) -> float:
    """Calculate comprehensive matching score considering multiple factors."""
    base_score = 0.0
    
    # 1. Keyword matching
    keywords = icd_code.get('keywords', [])
    for keyword in keywords:
        if keyword.lower() in text:
            # Weight by keyword length and specificity
            weight = len(keyword.split()) * 2.0
            base_score += weight
    
    # 2. Risk factor matching
    risk_factors = icd_code.get('risk_factors', [])
    patient_age = patient_data.get('patient_age', 0)
    comorbidities = patient_data.get('comorbidities', '').lower()
    
    for risk_factor in risk_factors:
        risk_factor_lower = risk_factor.lower()
        
        # Age-related risks
        if 'âge' in risk_factor_lower and patient_age > 70:
            base_score += 1.5
        
        # Comorbidity matching
        if risk_factor_lower in comorbidities:
            base_score += 2.0
        
        # Text matching
        if risk_factor_lower in text:
            base_score += 1.0
    
    # 3. Service-specific weighting
    service = patient_data.get('service', '').lower()
    category = icd_code.get('category', '').lower()
    
    service_category_mapping = {
        'icu': ['cardiovasculaire', 'respiratoire', 'infectieux'],
        'cardiologie': ['cardiovasculaire'],
        'pneumologie': ['respiratoire'],
        'neurologie': ['neurologique'],
        'néphrologie': ['rénal']
    }
    
    if service in service_category_mapping:
        if category in service_category_mapping[service]:
            base_score *= 1.3
    
    # 4. Severity and frequency weighting
    severity_score = icd_code.get('severity_score', 1)
    frequency_weight = icd_code.get('frequency_weight', 1.0)
    
    # Apply weights
    final_score = base_score * frequency_weight
    
    # Boost critical conditions in ICU setting
    if service == 'icu' and severity_score >= 4:
        final_score *= 1.2
    
    return final_score

def get_codes_by_category(category: str) -> List[Dict]:
    """Get all ICD codes for a specific category."""
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT icd_code, description, keywords, risk_factors, severity_score
        FROM icd_codes
        WHERE category = ?
        ORDER BY severity_score DESC, frequency_weight DESC
    ''', (category,))
    
    codes = []
    for row in cursor.fetchall():
        codes.append({
            'icd_code': row[0],
            'description': row[1],
            'keywords': json.loads(row[2]) if row[2] else [],
            'risk_factors': json.loads(row[3]) if row[3] else [],
            'severity_score': row[4]
        })
    
    conn.close()
    return codes

def suggest_related_codes(icd_code: str) -> List[Dict]:
    """Suggest related ICD codes based on category and keywords."""
    main_code = get_code_details(icd_code)
    if not main_code:
        return []
    
    # Find codes in same category with similar keywords
    conn = sqlite3.connect('medical_app.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT icd_code, description, keywords, severity_score
        FROM icd_codes
        WHERE category = ? AND icd_code != ?
        ORDER BY severity_score DESC
        LIMIT 5
    ''', (main_code['category'], icd_code))
    
    related_codes = []
    main_keywords = set(keyword.lower() for keyword in main_code.get('keywords', []))
    
    for row in cursor.fetchall():
        code_keywords = set(keyword.lower() for keyword in (json.loads(row[2]) if row[2] else []))
        
        # Calculate keyword similarity
        common_keywords = main_keywords.intersection(code_keywords)
        similarity_score = len(common_keywords) / max(len(main_keywords), 1)
        
        if similarity_score > 0.1:  # At least 10% similarity
            related_codes.append({
                'icd_code': row[0],
                'description': row[1],
                'keywords': json.loads(row[2]) if row[2] else [],
                'severity_score': row[3],
                'similarity_score': similarity_score
            })
    
    conn.close()
    
    # Sort by similarity
    related_codes.sort(key=lambda x: x['similarity_score'], reverse=True)
    
    return related_codes

def validate_icd_code(icd_code: str) -> Dict:
    """Validate if an ICD code exists and is properly formatted."""
    # Basic format validation (simplified)
    icd10_pattern = re.compile(r'^[A-Z]\d{2}(\.\d{1,2})?$')
    
    validation_result = {
        'valid': False,
        'exists': False,
        'formatted_correctly': bool(icd10_pattern.match(icd_code.upper())),
        'message': ''
    }
    
    if not validation_result['formatted_correctly']:
        validation_result['message'] = 'Format de code CIM-10 invalide'
        return validation_result
    
    # Check if code exists in database
    code_details = get_code_details(icd_code.upper())
    if code_details:
        validation_result['exists'] = True
        validation_result['valid'] = True
        validation_result['message'] = 'Code CIM-10 valide'
    else:
        validation_result['message'] = 'Code CIM-10 non trouvé dans la base de données'
    
    return validation_result
