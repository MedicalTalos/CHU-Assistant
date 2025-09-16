import re
import json
from datetime import datetime
from typing import Dict, List, Any
import streamlit as st

def validate_medical_data(case_data: Dict) -> Dict[str, Any]:
    """Validate medical case data before processing."""
    validation_result = {
        'valid': True,
        'errors': [],
        'warnings': [],
        'message': ''
    }
    
    # Required fields validation
    required_fields = ['patient_age', 'patient_gender', 'clinical_presentation', 'symptoms']
    
    for field in required_fields:
        if not case_data.get(field):
            validation_result['errors'].append(f"Le champ '{field}' est obligatoire")
    
    # Age validation
    patient_age = case_data.get('patient_age', 0)
    if not isinstance(patient_age, (int, float)) or patient_age < 0 or patient_age > 120:
        validation_result['errors'].append("L'âge du patient doit être entre 0 et 120 ans")
    
    # Gender validation
    patient_gender = case_data.get('patient_gender', '')
    valid_genders = ['Masculin', 'Féminin', 'Male', 'Female', 'M', 'F']
    if patient_gender not in valid_genders:
        validation_result['errors'].append("Le sexe du patient doit être spécifié")
    
    # Clinical presentation validation
    clinical_presentation = case_data.get('clinical_presentation', '')
    if len(clinical_presentation.strip()) < 10:
        validation_result['errors'].append("La présentation clinique doit contenir au moins 10 caractères")
    
    # Symptoms validation
    symptoms = case_data.get('symptoms', '')
    if len(symptoms.strip()) < 5:
        validation_result['errors'].append("Les symptômes doivent être décrits (au moins 5 caractères)")
    
    # Warning for generic terms
    generic_terms = [
        'arrêt cardio-respiratoire',
        'arrêt cardiaque',
        'décès',
        'mort subite'
    ]
    
    combined_text = f"{clinical_presentation} {symptoms}".lower()
    for term in generic_terms:
        if term in combined_text:
            validation_result['warnings'].append(f"Terme générique détecté: '{term}' - Considérez une description plus spécifique")
    
    # Set validation status
    if validation_result['errors']:
        validation_result['valid'] = False
        validation_result['message'] = f"Erreurs de validation: {len(validation_result['errors'])}"
    elif validation_result['warnings']:
        validation_result['message'] = f"Avertissements: {len(validation_result['warnings'])}"
    else:
        validation_result['message'] = "Données valides"
    
    return validation_result

def format_medical_report(case_data: Dict, prediction: Dict) -> str:
    """Format medical case data into a structured report."""
    
    report_template = f"""
RAPPORT MÉDICAL - CHU CONSTANTINE
=================================
Date de création: {datetime.now().strftime('%d/%m/%Y %H:%M')}
Médecin: Dr. {case_data.get('doctor_name', 'Non spécifié')}

INFORMATIONS PATIENT
===================
Âge: {case_data.get('patient_age', 'N/A')} ans
Sexe: {case_data.get('patient_gender', 'N/A')}
Service: {case_data.get('service', 'N/A')}
Date d'admission: {case_data.get('admission_date', 'N/A')}
Date de décès: {case_data.get('death_date', 'N/A')}

COMORBIDITÉS
============
{format_comorbidities(case_data.get('comorbidities', ''))}

PRÉSENTATION CLINIQUE
=====================
{case_data.get('clinical_presentation', 'Non spécifiée')}

ÉVOLUTION DES SYMPTÔMES
======================
{case_data.get('symptoms', 'Non spécifiée')}

DIAGNOSTIC INITIAL
==================
{case_data.get('current_diagnosis', 'Non spécifié')}

ANALYSE IA
==========
Code CIM-10: {prediction.get('icd_code', 'N/A')}
Description: {prediction.get('description', 'N/A')}
Niveau de confiance: {prediction.get('confidence', 0):.1%}

Justification clinique:
{prediction.get('reasoning', 'Non disponible')}

Facteurs de risque identifiés:
{format_list(prediction.get('risk_factors', []))}

NOTES MÉDICALES
===============
{case_data.get('doctor_notes', 'Aucune note')}

VALIDATION
==========
Ce diagnostic a été {'' if case_data.get('validated', False) else 'NON '}validé par le médecin traitant.
Date de validation: {datetime.now().strftime('%d/%m/%Y %H:%M')}

---
Rapport généré automatiquement par l'Assistant IA Médical - CHU Constantine
"""
    
    return report_template

def format_comorbidities(comorbidities_json: str) -> str:
    """Format comorbidities from JSON to readable text."""
    try:
        if isinstance(comorbidities_json, str):
            comorbidities = json.loads(comorbidities_json)
        else:
            comorbidities = comorbidities_json
        
        if isinstance(comorbidities, list) and comorbidities:
            return '\n'.join(f"- {comorbidity}" for comorbidity in comorbidities)
        else:
            return "Aucune comorbidité signalée"
    except (json.JSONDecodeError, TypeError):
        return str(comorbidities_json) if comorbidities_json else "Aucune comorbidité signalée"

def format_list(items: List[str]) -> str:
    """Format a list of items into readable text."""
    if not items:
        return "Aucun élément"
    return '\n'.join(f"- {item}" for item in items)

def clean_medical_text(text: str) -> str:
    """Clean and standardize medical text input."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Standardize common medical abbreviations
    abbreviations = {
        r'\bHTA\b': 'Hypertension artérielle',
        r'\bIDM\b': 'Infarctus du myocarde',
        r'\bAVC\b': 'Accident vasculaire cérébral',
        r'\bBPCO\b': 'Broncho-pneumopathie chronique obstructive',
        r'\bIRC\b': 'Insuffisance rénale chronique',
        r'\bIRA\b': 'Insuffisance rénale aiguë',
        r'\bOAP\b': 'Œdème aigu du poumon',
        r'\bICU\b': 'Unité de soins intensifs'
    }
    
    for abbrev, full_form in abbreviations.items():
        text = re.sub(abbrev, full_form, text, flags=re.IGNORECASE)
    
    return text

def extract_medical_keywords(text: str) -> List[str]:
    """Extract medical keywords from text."""
    # Common medical keywords to look for
    medical_terms = [
        'douleur', 'dyspnée', 'tachycardie', 'bradycardie', 'hypotension', 'hypertension',
        'fièvre', 'hypothermie', 'coma', 'convulsions', 'hémiplégie', 'paralysie',
        'œdème', 'ascite', 'ictère', 'cyanose', 'pâleur', 'sueurs', 'vomissements',
        'diarrhée', 'constipation', 'hématurie', 'protéinurie', 'anurie', 'oligurie',
        'toux', 'expectoration', 'hémoptysie', 'orthopnée', 'palpitations',
        'syncope', 'lipothymie', 'vertiges', 'céphalées', 'confusion'
    ]
    
    found_keywords = []
    text_lower = text.lower()
    
    for term in medical_terms:
        if term in text_lower:
            found_keywords.append(term)
    
    return found_keywords

def calculate_case_complexity(case_data: Dict) -> Dict[str, Any]:
    """Calculate the complexity score of a medical case."""
    complexity_score = 0
    complexity_factors = []
    
    # Age factor
    patient_age = case_data.get('patient_age', 0)
    if patient_age > 80:
        complexity_score += 2
        complexity_factors.append("Âge avancé (>80 ans)")
    elif patient_age > 65:
        complexity_score += 1
        complexity_factors.append("Patient âgé (>65 ans)")
    
    # Comorbidities factor
    comorbidities = case_data.get('comorbidities', '')
    try:
        if isinstance(comorbidities, str):
            comorbidities_list = json.loads(comorbidities) if comorbidities else []
        else:
            comorbidities_list = comorbidities or []
        
        comorbidity_count = len(comorbidities_list)
        if comorbidity_count >= 3:
            complexity_score += 3
            complexity_factors.append(f"Comorbidités multiples ({comorbidity_count})")
        elif comorbidity_count >= 2:
            complexity_score += 2
            complexity_factors.append(f"Comorbidités modérées ({comorbidity_count})")
        elif comorbidity_count >= 1:
            complexity_score += 1
            complexity_factors.append(f"Comorbidité présente ({comorbidity_count})")
    except (json.JSONDecodeError, TypeError):
        pass
    
    # Clinical presentation complexity
    clinical_text = case_data.get('clinical_presentation', '')
    symptoms_text = case_data.get('symptoms', '')
    
    medical_keywords = extract_medical_keywords(f"{clinical_text} {symptoms_text}")
    keyword_count = len(medical_keywords)
    
    if keyword_count >= 8:
        complexity_score += 3
        complexity_factors.append("Présentation clinique complexe")
    elif keyword_count >= 5:
        complexity_score += 2
        complexity_factors.append("Présentation clinique modérée")
    elif keyword_count >= 3:
        complexity_score += 1
        complexity_factors.append("Présentation clinique simple")
    
    # Service factor (ICU cases are more complex)
    service = case_data.get('service', '')
    if service.upper() == 'ICU':
        complexity_score += 2
        complexity_factors.append("Admission en soins intensifs")
    
    # Determine complexity level
    if complexity_score >= 8:
        complexity_level = "Très élevée"
    elif complexity_score >= 6:
        complexity_level = "Élevée"
    elif complexity_score >= 4:
        complexity_level = "Modérée"
    elif complexity_score >= 2:
        complexity_level = "Faible"
    else:
        complexity_level = "Très faible"
    
    return {
        'score': complexity_score,
        'level': complexity_level,
        'factors': complexity_factors,
        'recommendation': get_complexity_recommendation(complexity_level)
    }

def get_complexity_recommendation(complexity_level: str) -> str:
    """Get recommendations based on case complexity."""
    recommendations = {
        "Très élevée": "Cas complexe nécessitant une analyse approfondie et une validation par un médecin senior.",
        "Élevée": "Cas complexe recommandant une révision par un médecin expérimenté.",
        "Modérée": "Cas standard avec validation recommandée.",
        "Faible": "Cas simple pouvant être traité en routine.",
        "Très faible": "Cas très simple avec faible risque d'erreur diagnostique."
    }
    
    return recommendations.get(complexity_level, "Évaluation recommandée")

def export_to_pdf(data: str, filename: str) -> bytes:
    """Export data to PDF format (simplified implementation)."""
    # This is a placeholder - in production you would use a proper PDF library like reportlab
    # For now, returning the text data as bytes
    return data.encode('utf-8')

def anonymize_patient_data(case_data: Dict) -> Dict:
    """Anonymize patient data for research or export purposes."""
    anonymized_data = case_data.copy()
    
    # Remove or hash identifying information
    fields_to_remove = ['patient_name', 'patient_id', 'admission_number', 'room_number']
    
    for field in fields_to_remove:
        if field in anonymized_data:
            del anonymized_data[field]
    
    # Replace exact age with age range
    if 'patient_age' in anonymized_data:
        age = anonymized_data['patient_age']
        if age < 18:
            age_range = "0-17"
        elif age < 30:
            age_range = "18-29"
        elif age < 50:
            age_range = "30-49"
        elif age < 65:
            age_range = "50-64"
        elif age < 80:
            age_range = "65-79"
        else:
            age_range = "80+"
        
        anonymized_data['age_range'] = age_range
        del anonymized_data['patient_age']
    
    # Add anonymization timestamp
    anonymized_data['anonymized_at'] = datetime.now().isoformat()
    
    return anonymized_data

def get_medical_quality_score(case_data: Dict, prediction: Dict) -> Dict[str, Any]:
    """Calculate a quality score for the medical case analysis."""
    quality_factors = {}
    total_score = 0
    max_score = 0
    
    # Data completeness (30% weight)
    completeness_score = 0
    required_fields = ['clinical_presentation', 'symptoms', 'patient_age', 'patient_gender']
    optional_fields = ['comorbidities', 'current_diagnosis', 'doctor_notes']
    
    for field in required_fields:
        if case_data.get(field) and len(str(case_data[field]).strip()) > 0:
            completeness_score += 2
        max_score += 2
    
    for field in optional_fields:
        if case_data.get(field) and len(str(case_data[field]).strip()) > 0:
            completeness_score += 1
        max_score += 1
    
    quality_factors['completeness'] = {
        'score': completeness_score,
        'max_score': max_score,
        'percentage': (completeness_score / max_score * 100) if max_score > 0 else 0
    }
    total_score += completeness_score
    
    # AI confidence (25% weight)
    ai_confidence = prediction.get('confidence', 0)
    confidence_score = ai_confidence * 5  # Scale to 0-5
    max_confidence_score = 5
    
    quality_factors['ai_confidence'] = {
        'score': confidence_score,
        'max_score': max_confidence_score,
        'percentage': ai_confidence * 100
    }
    total_score += confidence_score
    max_score += max_confidence_score
    
    # Clinical detail quality (25% weight)
    clinical_text = f"{case_data.get('clinical_presentation', '')} {case_data.get('symptoms', '')}"
    detail_score = min(5, len(extract_medical_keywords(clinical_text)) * 0.5)
    max_detail_score = 5
    
    quality_factors['clinical_detail'] = {
        'score': detail_score,
        'max_score': max_detail_score,
        'percentage': (detail_score / max_detail_score * 100)
    }
    total_score += detail_score
    max_score += max_detail_score
    
    # Risk factor alignment (20% weight)
    risk_alignment_score = 0
    if prediction.get('risk_factors'):
        # This would be more sophisticated in production
        risk_alignment_score = min(3, len(prediction['risk_factors']) * 0.5)
    
    max_risk_score = 3
    quality_factors['risk_alignment'] = {
        'score': risk_alignment_score,
        'max_score': max_risk_score,
        'percentage': (risk_alignment_score / max_risk_score * 100)
    }
    total_score += risk_alignment_score
    max_score += max_risk_score
    
    # Overall quality score
    overall_percentage = (total_score / max_score * 100) if max_score > 0 else 0
    
    # Quality level
    if overall_percentage >= 90:
        quality_level = "Excellent"
    elif overall_percentage >= 80:
        quality_level = "Très bon"
    elif overall_percentage >= 70:
        quality_level = "Bon"
    elif overall_percentage >= 60:
        quality_level = "Acceptable"
    else:
        quality_level = "À améliorer"
    
    return {
        'overall_score': total_score,
        'max_score': max_score,
        'percentage': overall_percentage,
        'level': quality_level,
        'factors': quality_factors,
        'recommendations': get_quality_recommendations(quality_factors)
    }

def get_quality_recommendations(quality_factors: Dict) -> List[str]:
    """Get recommendations to improve case quality."""
    recommendations = []
    
    if quality_factors['completeness']['percentage'] < 80:
        recommendations.append("Compléter les informations manquantes (comorbidités, diagnostic initial)")
    
    if quality_factors['ai_confidence']['percentage'] < 70:
        recommendations.append("Fournir plus de détails cliniques pour améliorer la précision de l'IA")
    
    if quality_factors['clinical_detail']['percentage'] < 60:
        recommendations.append("Enrichir la description clinique avec plus de symptômes spécifiques")
    
    if quality_factors['risk_alignment']['percentage'] < 50:
        recommendations.append("Vérifier la cohérence entre les facteurs de risque et le diagnostic")
    
    if not recommendations:
        recommendations.append("Qualité excellente - aucune amélioration nécessaire")
    
    return recommendations
