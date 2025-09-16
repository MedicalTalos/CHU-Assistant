import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
import json

# Import custom modules
from auth import authenticate_user, check_session, logout_user, is_locked_out, register_failed_attempt, check_admin_exists, create_initial_admin
from database import init_database, log_medical_case, get_statistics, get_user_cases
from ai_models import predict_death_cause, get_ai_confidence_score
from medical_codes import get_icd_codes, search_codes_by_symptoms, get_code_details
from dashboard import render_dashboard, render_statistics
from translations import get_translations, set_language
from utils import export_to_pdf, validate_medical_data, format_medical_report

# Initialize database
init_database()

# Page configuration
st.set_page_config(
    page_title="CHU Constantine - Assistant IA Médical",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Session state initialization
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'language' not in st.session_state:
    st.session_state.language = 'fr'
if 'session_start' not in st.session_state:
    st.session_state.session_start = None

# Language selector
col1, col2 = st.columns([3, 1])
with col2:
    language = st.selectbox(
        "Langue / اللغة",
        options=['fr', 'ar'],
        index=0 if st.session_state.language == 'fr' else 1,
        format_func=lambda x: "Français" if x == 'fr' else "العربية"
    )
    if language != st.session_state.language:
        st.session_state.language = language
        st.rerun()

# Get translations
t = get_translations(st.session_state.language)

def main():
    # Check session timeout (30 minutes)
    if st.session_state.authenticated and st.session_state.session_start:
        session_duration = datetime.now() - st.session_state.session_start
        if session_duration > timedelta(minutes=30):
            st.warning(t['session_expired'])
            logout_user()
            st.rerun()

    # Authentication check
    if not st.session_state.authenticated:
        show_login_page()
    else:
        show_main_application()

def show_login_page():
    st.title(f"🏥 {t['app_title']}")
    st.markdown(f"### {t['login_subtitle']}")
    
    # Check if initial setup is needed
    if not check_admin_exists():
        show_initial_setup()
        return
    
    # Check if user is locked out
    if is_locked_out():
        st.error(t['account_locked'])
        st.info(t['contact_admin'])
        return
    
    with st.form("login_form"):
        username = st.text_input(t['username'])
        password = st.text_input(t['password'], type="password")
        submitted = st.form_submit_button(t['login_button'])
        
        if submitted:
            if username and password:
                user_data = authenticate_user(username, password)
                if user_data:
                    st.session_state.authenticated = True
                    st.session_state.user_id = user_data['id']
                    st.session_state.username = user_data['username']
                    st.session_state.role = user_data['role']
                    st.session_state.session_start = datetime.now()
                    st.success(t['login_success'])
                    st.rerun()
                else:
                    register_failed_attempt()
                    st.error(t['invalid_credentials'])
            else:
                st.error(t['fill_all_fields'])

def show_initial_setup():
    """Show secure initial setup page for creating the first admin user."""
    st.title("🔧 Initial Setup Required")
    st.warning("No administrator account exists. Please create the initial admin user to secure your system.")
    
    # Check for setup token for security
    setup_token = os.getenv('SETUP_TOKEN')
    if not setup_token:
        st.error("⚠️ SECURITY: Setup requires a SETUP_TOKEN environment variable to prevent unauthorized access.")
        st.info("Please set the SETUP_TOKEN environment variable and restart the application.")
        st.code("export SETUP_TOKEN=your-secure-random-token")
        st.stop()
    
    # Token verification form
    if 'setup_token_verified' not in st.session_state:
        st.session_state.setup_token_verified = False
    
    if not st.session_state.setup_token_verified:
        with st.form("token_verification"):
            st.markdown("### Security Token Required")
            entered_token = st.text_input("Enter Setup Token", type="password", help="This token was provided to you by the system administrator")
            verify_submitted = st.form_submit_button("Verify Token")
            
            if verify_submitted:
                if entered_token == setup_token:
                    st.session_state.setup_token_verified = True
                    st.success("Token verified! You can now create the admin account.")
                    st.rerun()
                else:
                    st.error("Invalid setup token. Access denied.")
        st.stop()
    
    st.markdown("### Security Requirements:")
    st.markdown("- Username must be at least 3 characters")
    st.markdown("- Password must be at least 12 characters long")
    st.markdown("- Use a strong, unique password")
    
    with st.form("initial_setup_form"):
        admin_username = st.text_input("Admin Username", value="admin")
        admin_password = st.text_input("Admin Password", type="password", help="Minimum 12 characters required")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Admin Account")
        
        if submitted:
            if len(admin_username) < 3:
                st.error("Username must be at least 3 characters long.")
            elif len(admin_password) < 12:
                st.error("Password must be at least 12 characters long.")
            elif admin_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    create_initial_admin(admin_username, admin_password)
                    st.success("Admin account created successfully! You can now log in.")
                    # Clear the token verification to disable further setup
                    if 'setup_token_verified' in st.session_state:
                        del st.session_state['setup_token_verified']
                    st.balloons()
                    st.rerun()
                except ValueError as e:
                    st.error(f"Setup failed: {str(e)}")

def show_main_application():
    # Sidebar navigation
    with st.sidebar:
        st.title(f"{t['welcome']} {st.session_state.username}")
        st.write(f"{t['role']}: {st.session_state.role}")
        
        # Navigation menu
        page = st.radio(
            t['navigation'],
            [
                t['new_case'],
                t['dashboard'],
                t['statistics'],
                t['my_cases'],
                t['icd_codes']
            ]
        )
        
        st.markdown("---")
        if st.button(t['logout']):
            logout_user()
            st.rerun()
    
    # Main content based on selected page
    if page == t['new_case']:
        show_new_case_page()
    elif page == t['dashboard']:
        show_dashboard_page()
    elif page == t['statistics']:
        show_statistics_page()
    elif page == t['my_cases']:
        show_my_cases_page()
    elif page == t['icd_codes']:
        show_icd_codes_page()

def show_new_case_page():
    st.title(f"📝 {t['new_medical_case']}")
    
    with st.form("medical_case_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            patient_age = st.number_input(t['patient_age'], min_value=0, max_value=120, value=65)
            patient_gender = st.selectbox(t['patient_gender'], [t['male'], t['female']])
            admission_date = st.date_input(t['admission_date'], value=datetime.now().date())
            death_date = st.date_input(t['death_date'], value=datetime.now().date())
            
        with col2:
            service = st.selectbox(
                t['medical_service'],
                ['ICU', 'Cardiologie', 'Pneumologie', 'Neurologie', 'Chirurgie', 'Médecine Interne', 'Autre']
            )
            comorbidities = st.multiselect(
                t['comorbidities'],
                ['Diabète', 'HTA', 'Cardiopathie', 'BPCO', 'IRC', 'Cancer', 'AVC antérieur', 'Autre']
            )
        
        # Medical details
        st.markdown(f"### {t['medical_details']}")
        
        clinical_presentation = st.text_area(
            t['clinical_presentation'],
            placeholder=t['clinical_presentation_placeholder']
        )
        
        symptoms = st.text_area(
            t['symptoms_evolution'],
            placeholder=t['symptoms_placeholder']
        )
        
        current_diagnosis = st.text_input(
            t['current_diagnosis'],
            placeholder=t['current_diagnosis_placeholder']
        )
        
        # AI Analysis section
        st.markdown(f"### {t['ai_analysis']}")
        use_ai = st.checkbox(t['use_ai_prediction'], value=True)
        
        submitted = st.form_submit_button(t['analyze_case'])
        
        if submitted:
            # Validate form data
            validation_result = validate_medical_data({
                'patient_age': patient_age,
                'patient_gender': patient_gender,
                'clinical_presentation': clinical_presentation,
                'symptoms': symptoms,
                'current_diagnosis': current_diagnosis
            })
            
            if not validation_result['valid']:
                st.error(validation_result['message'])
                return
            
            # Create medical case data
            case_data = {
                'user_id': st.session_state.user_id,
                'patient_age': patient_age,
                'patient_gender': patient_gender,
                'admission_date': admission_date.isoformat(),
                'death_date': death_date.isoformat(),
                'service': service,
                'comorbidities': json.dumps(comorbidities),
                'clinical_presentation': clinical_presentation,
                'symptoms': symptoms,
                'current_diagnosis': current_diagnosis,
                'created_at': datetime.now().isoformat()
            }
            
            # AI Prediction
            if use_ai:
                with st.spinner(t['analyzing_case']):
                    ai_prediction = predict_death_cause(case_data)
                    
                    # Check if AI prediction returned an error
                    if ai_prediction and 'error' in ai_prediction:
                        st.error(f"{t['ai_analysis_failed']}: {ai_prediction['error']['message']}")
                        return
                    
                    # Check if we have valid predictions
                    if ai_prediction and 'predictions' in ai_prediction and ai_prediction['predictions']:
                        st.success(t['analysis_complete'])
                        
                        # Display AI predictions
                        st.markdown(f"### {t['ai_predictions']}")
                        
                        for i, prediction in enumerate(ai_prediction['predictions'][:3]):
                            confidence_pct = prediction.get('confidence', 0.0)
                            with st.expander(f"{prediction.get('icd_code', 'N/A')} - {prediction.get('description', 'N/A')} ({confidence_pct:.1%})"):
                                st.write(f"**{t['confidence_score']}:** {confidence_pct:.1%}")
                                st.write(f"**{t['reasoning']}:** {prediction.get('reasoning', 'N/A')}")
                                risk_factors = prediction.get('risk_factors', [])
                                if risk_factors:
                                    st.write(f"**{t['risk_factors']}:** {', '.join(risk_factors)}")
                        
                        # Allow doctor to select or modify prediction
                        st.markdown(f"### {t['final_diagnosis']}")
                        selected_prediction = st.selectbox(
                            t['select_diagnosis'],
                            options=range(len(ai_prediction['predictions'])),
                            format_func=lambda x: f"{ai_prediction['predictions'][x].get('icd_code', 'N/A')} - {ai_prediction['predictions'][x].get('description', 'N/A')}"
                        )
                        
                        doctor_notes = st.text_area(t['doctor_notes'])
                        
                        # Save case
                        if st.button(t['save_case']):
                            final_prediction = ai_prediction['predictions'][selected_prediction]
                            case_data.update({
                                'ai_prediction': json.dumps(ai_prediction),
                                'final_icd_code': final_prediction.get('icd_code', ''),
                                'final_diagnosis': final_prediction.get('description', ''),
                                'doctor_notes': doctor_notes,
                                'confidence_score': final_prediction.get('confidence', 0.5)
                            })
                            
                            case_id = log_medical_case(case_data)
                            if case_id:
                                st.success(f"{t['case_saved']} ID: {case_id}")
                                # Generate and download report
                                report_data = format_medical_report(case_data, final_prediction)
                                st.download_button(
                                    label=t['download_report'],
                                    data=report_data,
                                    file_name=f"rapport_medical_{case_id}.pdf",
                                    mime="application/pdf"
                                )
                            else:
                                st.error(t['save_error'])
                    else:
                        st.error(t['ai_analysis_failed'])
            else:
                # Manual entry without AI
                manual_icd_code = st.text_input(t['manual_icd_code'])
                manual_diagnosis = st.text_input(t['manual_diagnosis'])
                doctor_notes = st.text_area(t['doctor_notes'])
                
                if st.button(t['save_case']):
                    case_data.update({
                        'final_icd_code': manual_icd_code,
                        'final_diagnosis': manual_diagnosis,
                        'doctor_notes': doctor_notes,
                        'confidence_score': 1.0  # Manual entry has full confidence
                    })
                    
                    case_id = log_medical_case(case_data)
                    if case_id:
                        st.success(f"{t['case_saved']} ID: {case_id}")
                    else:
                        st.error(t['save_error'])

def show_dashboard_page():
    st.title(f"📊 {t['dashboard']}")
    render_dashboard(st.session_state.user_id, st.session_state.language)

def show_statistics_page():
    st.title(f"📈 {t['medical_statistics']}")
    render_statistics(st.session_state.language)

def show_my_cases_page():
    st.title(f"📋 {t['my_cases']}")
    
    cases = get_user_cases(st.session_state.user_id)
    
    if cases:
        df = pd.DataFrame(cases)
        df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
        
        # Display cases table
        st.dataframe(
            df[['id', 'patient_age', 'service', 'final_icd_code', 'final_diagnosis', 'confidence_score', 'created_at']],
            column_config={
                'id': t['case_id'],
                'patient_age': t['patient_age'],
                'service': t['medical_service'],
                'final_icd_code': t['icd_code'],
                'final_diagnosis': t['diagnosis'],
                'confidence_score': t['confidence'],
                'created_at': t['date_created']
            },
            use_container_width=True
        )
        
        # Export functionality
        if st.button(t['export_cases']):
            csv_data = df.to_csv(index=False)
            st.download_button(
                label=t['download_csv'],
                data=csv_data,
                file_name=f"mes_cas_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    else:
        st.info(t['no_cases_found'])

def show_icd_codes_page():
    st.title(f"📚 {t['icd_codes_database']}")
    
    # Search functionality
    search_term = st.text_input(t['search_codes'])
    
    if search_term:
        # Search by symptoms or keywords
        results = search_codes_by_symptoms(search_term)
        if results:
            st.markdown(f"### {t['search_results']}")
            for code in results:
                with st.expander(f"{code['icd_code']} - {code['description']}"):
                    code_details = get_code_details(code['icd_code'])
                    if code_details:
                        st.write(f"**{t['category']}:** {code_details.get('category', 'N/A')}")
                        st.write(f"**{t['keywords']}:** {', '.join(code_details.get('keywords', []))}")
                        if code_details.get('risk_factors'):
                            st.write(f"**{t['risk_factors']}:** {', '.join(code_details['risk_factors'])}")
        else:
            st.info(t['no_results_found'])
    
    # Display all ICD codes
    st.markdown(f"### {t['all_icd_codes']}")
    all_codes = get_icd_codes()
    
    if all_codes:
        # Group by category
        categories = {}
        for code in all_codes:
            category = code.get('category', 'Autre')
            if category not in categories:
                categories[category] = []
            categories[category].append(code)
        
        for category, codes in categories.items():
            with st.expander(f"{category} ({len(codes)} codes)"):
                for code in codes:
                    st.write(f"**{code['icd_code']}** - {code['description']}")

if __name__ == "__main__":
    main()
