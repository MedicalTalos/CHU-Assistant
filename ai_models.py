import json
import os
import sys
from datetime import datetime
from openai import OpenAI
# Removed Anthropic dependency as requested by user

# OpenAI-only implementation as requested by user

# Initialize AI clients
def init_ai_clients():
    """Initialize OpenAI client."""
    openai_key = os.getenv('OPENAI_API_KEY')
    
    clients = {}
    
    if openai_key:
        clients['openai'] = OpenAI(api_key=openai_key)
    else:
        print("Warning: OPENAI_API_KEY not found. AI features will not work.")
    
    return clients

# Global clients initialization
AI_CLIENTS = init_ai_clients()

def predict_death_cause(case_data):
    """
    Use OpenAI to predict the most likely cause of death
    based on clinical presentation and medical history.
    """
    
    # Normalize and validate input data to prevent runtime errors
    normalized_case_data = normalize_case_data(case_data)
    if 'error' in normalized_case_data:
        return normalized_case_data
    
    # Prepare the medical context for AI analysis
    medical_context = format_medical_context(normalized_case_data)
    
    predictions = []
    
    # Use OpenAI gpt-4o-mini for medical analysis
    if 'openai' in AI_CLIENTS:
        gpt_prediction = get_openai_prediction(medical_context, normalized_case_data)
        if isinstance(gpt_prediction, dict) and 'error' in gpt_prediction:
            return gpt_prediction  # Return error to UI
        elif gpt_prediction:
            predictions.extend(gpt_prediction)
    else:
        return {
            'error': {
                'type': 'configuration_error',
                'message': 'OpenAI client not available. Please check your API key.'
            }
        }
    
    # Combine and rank predictions
    if predictions:
        final_predictions = combine_ai_predictions(predictions, normalized_case_data)
        return {
            'predictions': final_predictions[:5],  # Top 5 predictions
            'analysis_timestamp': datetime.now().isoformat(),
            'models_used': list(AI_CLIENTS.keys())
        }
    
    return {
        'error': {
            'type': 'prediction_error',
            'message': 'No valid predictions could be generated from the provided medical data.'
        }
    }

def normalize_case_data(case_data):
    """Normalize and validate case data to prevent runtime errors."""
    if not case_data or not isinstance(case_data, dict):
        return {
            'error': {
                'type': 'validation_error',
                'message': 'Invalid case data provided.'
            }
        }
    
    # Normalize patient age
    try:
        patient_age = case_data.get('patient_age', 65)
        if isinstance(patient_age, str):
            if patient_age.isdigit():
                patient_age = int(patient_age)
            else:
                patient_age = 65  # Default fallback
        case_data['patient_age'] = int(patient_age) if patient_age else 65
    except (ValueError, TypeError):
        case_data['patient_age'] = 65
    
    # Normalize string fields
    string_fields = ['patient_gender', 'service', 'clinical_presentation', 'symptoms']
    for field in string_fields:
        value = case_data.get(field, '')
        case_data[field] = str(value) if value else ''
    
    # Normalize comorbidities (could be JSON string or list)
    comorbidities = case_data.get('comorbidities', '')
    if isinstance(comorbidities, (list, tuple)):
        case_data['comorbidities'] = ', '.join(str(c) for c in comorbidities)
    else:
        case_data['comorbidities'] = str(comorbidities) if comorbidities else ''
    
    return case_data

def format_medical_context(case_data):
    """Format case data into a structured medical context for AI analysis."""
    
    # Safely extract data with defaults to prevent KeyError crashes
    patient_age = case_data.get('patient_age', 'Non spécifié')
    patient_gender = case_data.get('patient_gender', 'Non spécifié')
    service = case_data.get('service', 'Non spécifié')
    admission_date = case_data.get('admission_date', 'Non spécifiée')
    death_date = case_data.get('death_date', 'Non spécifiée')
    clinical_presentation = case_data.get('clinical_presentation', 'Non spécifiée')
    symptoms = case_data.get('symptoms', 'Non spécifiés')
    comorbidities = case_data.get('comorbidities', 'Non spécifiées')
    current_diagnosis = case_data.get('current_diagnosis', 'Non spécifié')
    
    context = f"""
CONTEXTE MÉDICAL - CHU CONSTANTINE
========================================

INFORMATIONS PATIENT:
- Âge: {patient_age} ans
- Sexe: {patient_gender}
- Service: {service}
- Date d'admission: {admission_date}
- Date de décès: {death_date}

COMORBIDITÉS:
{comorbidities}

PRÉSENTATION CLINIQUE:
{clinical_presentation}

ÉVOLUTION DES SYMPTÔMES:
{symptoms}

DIAGNOSTIC INITIAL:
{current_diagnosis}

CONTEXTE HOSPITALIER:
- Établissement: CHU Constantine (Algérie)
- Pratiques locales: Les médecins utilisent souvent "Arrêt cardio-respiratoire" comme cause générique
- Objectif: Standardisation selon les codes CIM-10/CIM-11
"""
    return context

# Claude/Anthropic functionality removed as requested by user

def get_openai_prediction(medical_context, case_data):
    """Get prediction from OpenAI GPT-5."""
    try:
        client = AI_CLIENTS['openai']
        
        prompt = f"""
{medical_context}

Vous êtes un médecin expert en médecine légale spécialisé dans la codification des causes de décès selon CIM-10/CIM-11. 

Analysez ce cas du CHU Constantine et déterminez les 5 causes de décès les plus probables, classées par ordre de probabilité.

CONSIGNES:
1. Évitez les termes génériques comme "Arrêt cardio-respiratoire"
2. Utilisez des codes CIM-10 précis
3. Justifiez chaque diagnostic avec les éléments cliniques
4. Donnez un score de confiance (0.0 à 1.0)
5. Listez les facteurs de risque identificés

Répondez en JSON valide avec cette structure:
{{
    "predictions": [
        {{
            "icd_code": "I21.9",
            "description": "Description médicale précise",
            "reasoning": "Justification clinique détaillée",
            "confidence": 0.85,
            "risk_factors": ["facteur1", "facteur2"],
            "supporting_symptoms": ["symptome1", "symptome2"]
        }}
    ]
}}

IMPORTANT: La valeur 'confidence' doit être un nombre décimal entre 0.0 et 1.0.
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # Using gpt-4o-mini for JSON mode support
            messages=[
                {
                    "role": "system", 
                    "content": "Vous êtes un médecin expert en codification médicale CIM-10/CIM-11."
                },
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=3000
        )
        
        response_text = response.choices[0].message.content
        
        try:
            prediction_data = json.loads(response_text)
        except json.JSONDecodeError as json_error:
            print(f"JSON parsing error: {json_error}")
            print(f"Raw response: {response_text}")
            return None
        
        # Validate prediction structure
        if not isinstance(prediction_data, dict) or 'predictions' not in prediction_data:
            print(f"Invalid prediction structure: {prediction_data}")
            return None
        
        # Add model source to each prediction
        for pred in prediction_data.get('predictions', []):
            pred['model'] = 'openai'
            pred['model_version'] = 'gpt-4o-mini'
            
            # Ensure confidence is a valid number
            if 'confidence' in pred:
                try:
                    pred['confidence'] = float(pred['confidence'])
                    pred['confidence'] = max(0.0, min(1.0, pred['confidence']))  # Clamp between 0-1
                except (ValueError, TypeError):
                    pred['confidence'] = 0.5  # Default fallback
        
        return prediction_data.get('predictions', [])
        
    except Exception as e:
        print(f"OpenAI prediction error: {e}")
        return {
            'error': {
                'type': 'openai_error',
                'message': f'AI analysis failed: {str(e)}'
            }
        }

def combine_ai_predictions(predictions, case_data):
    """Combine predictions from multiple AI models and rank them."""
    # Weight predictions based on model performance and case-specific factors
    weighted_predictions = []
    
    for pred in predictions:
        # Calculate weighted confidence score
        base_confidence = pred.get('confidence', 0.5)
        
        # Model-specific weighting (OpenAI only)
        model_weight = 1.0
        
        # Case-specific adjustments
        case_weight = calculate_case_weight(pred, case_data)
        
        weighted_confidence = base_confidence * model_weight * case_weight
        
        pred['weighted_confidence'] = min(1.0, weighted_confidence)
        weighted_predictions.append(pred)
    
    # Remove duplicates and merge similar predictions
    merged_predictions = merge_similar_predictions(weighted_predictions)
    
    # Sort by weighted confidence
    final_predictions = sorted(
        merged_predictions, 
        key=lambda x: x['weighted_confidence'], 
        reverse=True
    )
    
    return final_predictions

def calculate_case_weight(prediction, case_data):
    """Calculate case-specific weighting factors with type-safe operations."""
    weight = 1.0
    
    # Age-based adjustments (safely handle various types)
    try:
        patient_age = case_data.get('patient_age', 65)
        if isinstance(patient_age, str):
            patient_age = int(patient_age) if patient_age.isdigit() else 65
        patient_age = int(patient_age) if patient_age else 65
        
        if patient_age > 80:
            # Higher weight for geriatric conditions
            geriatric_conditions = ['I50', 'J44', 'N18', 'I21']
            if any(code in prediction.get('icd_code', '') for code in geriatric_conditions):
                weight *= 1.2
    except (ValueError, TypeError):
        pass  # Use default weight if age conversion fails
    
    # Service-specific adjustments
    service = str(case_data.get('service', '')).upper()
    if service == 'ICU':
        # Higher weight for critical conditions
        critical_codes = ['I46', 'A41', 'R57', 'J96']
        if any(code in prediction.get('icd_code', '') for code in critical_codes):
            weight *= 1.3
    
    # Comorbidity matching (safely handle None/empty values)
    try:
        comorbidities = str(case_data.get('comorbidities', '') or '').lower()
        reasoning = str(prediction.get('reasoning', '') or '').lower()
        
        if 'diabète' in comorbidities and 'diabetes' in reasoning:
            weight *= 1.1
    except (AttributeError, TypeError):
        pass  # Skip comorbidity weighting if data is invalid
    
    return weight

def merge_similar_predictions(predictions):
    """Merge similar predictions from different models."""
    merged = {}
    
    for pred in predictions:
        icd_code = pred.get('icd_code')
        
        if icd_code in merged:
            # Merge with existing prediction
            existing = merged[icd_code]
            # Use higher confidence
            if pred['weighted_confidence'] > existing['weighted_confidence']:
                merged[icd_code] = pred
                merged[icd_code]['models_agreement'] = True
        else:
            merged[icd_code] = pred
            merged[icd_code]['models_agreement'] = False
    
    return list(merged.values())

def get_ai_confidence_score(prediction_data):
    """Calculate overall AI confidence score for a case."""
    if not prediction_data or 'predictions' not in prediction_data:
        return 0.0
    
    predictions = prediction_data['predictions']
    if not predictions:
        return 0.0
    
    # Use highest confidence as base score
    max_confidence = max(pred.get('confidence', 0.0) for pred in predictions)
    
    # Adjust based on models agreement
    agreement_bonus = 0.0
    if len(predictions) > 1:
        # Check if multiple models agree on similar diagnoses
        similar_count = sum(1 for pred in predictions if pred.get('models_agreement', False))
        agreement_bonus = min(0.2, similar_count * 0.1)
    
    return min(1.0, max_confidence + agreement_bonus)

def learn_from_feedback(case_id, ai_prediction, doctor_correction, feedback_score):
    """
    Learn from doctor corrections to improve future predictions.
    This is a placeholder for a more sophisticated learning system.
    """
    # In a production system, this would:
    # 1. Store the feedback in a learning database
    # 2. Adjust model weights based on accuracy
    # 3. Fine-tune prediction algorithms
    # 4. Update risk factor weightings
    
    feedback_data = {
        'case_id': case_id,
        'ai_prediction': ai_prediction,
        'doctor_correction': doctor_correction,
        'feedback_score': feedback_score,
        'timestamp': datetime.now().isoformat()
    }
    
    # Log feedback for future model improvement
    print(f"Learning feedback logged: {feedback_data}")
    
    return True
