"""
Translation system for the CHU Constantine Medical AI Assistant.
Supports French and Arabic languages.
"""

def get_translations(language: str) -> dict:
    """Get translations for the specified language."""
    
    if language == 'ar':
        return get_arabic_translations()
    else:
        return get_french_translations()

def get_french_translations() -> dict:
    """French translations (default language)."""
    return {
        # App metadata
        'app_title': 'CHU Constantine - Assistant IA Médical',
        'login_subtitle': 'Standardisation des Causes de Décès',
        'app_description': 'Système intelligent de codification CIM-10/CIM-11',
        
        # Authentication
        'username': 'Nom d\'utilisateur',
        'password': 'Mot de passe',
        'login_button': 'Se connecter',
        'logout': 'Déconnexion',
        'login_success': 'Connexion réussie',
        'invalid_credentials': 'Identifiants incorrects',
        'account_locked': 'Compte verrouillé après trop de tentatives',
        'contact_admin': 'Contactez l\'administrateur pour débloquer votre compte',
        'session_expired': 'Session expirée - Veuillez vous reconnecter',
        'fill_all_fields': 'Veuillez remplir tous les champs',
        
        # Navigation
        'welcome': 'Bienvenue',
        'role': 'Rôle',
        'navigation': 'Navigation',
        'new_case': 'Nouveau cas',
        'dashboard': 'Tableau de bord',
        'statistics': 'Statistiques',
        'my_cases': 'Mes cas',
        'icd_codes': 'Codes CIM',
        
        # Medical form
        'new_medical_case': 'Nouveau cas médical',
        'patient_age': 'Âge du patient',
        'patient_gender': 'Sexe du patient',
        'male': 'Masculin',
        'female': 'Féminin',
        'admission_date': 'Date d\'admission',
        'death_date': 'Date de décès',
        'medical_service': 'Service médical',
        'comorbidities': 'Comorbidités',
        'medical_details': 'Détails médicaux',
        'clinical_presentation': 'Présentation clinique',
        'clinical_presentation_placeholder': 'Décrivez l\'état clinique du patient à l\'admission...',
        'symptoms_evolution': 'Évolution des symptômes',
        'symptoms_placeholder': 'Décrivez l\'évolution des symptômes jusqu\'au décès...',
        'current_diagnosis': 'Diagnostic actuel',
        'current_diagnosis_placeholder': 'Diagnostic porté par l\'équipe médicale',
        
        # AI Analysis
        'ai_analysis': 'Analyse IA',
        'use_ai_prediction': 'Utiliser l\'analyse IA',
        'analyze_case': 'Analyser le cas',
        'analyzing_case': 'Analyse en cours...',
        'analysis_complete': 'Analyse terminée',
        'ai_predictions': 'Prédictions IA',
        'confidence_score': 'Score de confiance',
        'reasoning': 'Raisonnement',
        'risk_factors': 'Facteurs de risque',
        'final_diagnosis': 'Diagnostic final',
        'select_diagnosis': 'Sélectionner le diagnostic',
        'doctor_notes': 'Notes du médecin',
        'save_case': 'Enregistrer le cas',
        'case_saved': 'Cas enregistré avec succès',
        'download_report': 'Télécharger le rapport',
        'save_error': 'Erreur lors de l\'enregistrement',
        'ai_analysis_failed': 'Échec de l\'analyse IA',
        'manual_icd_code': 'Code CIM manuel',
        'manual_diagnosis': 'Diagnostic manuel',
        
        # Dashboard & Statistics
        'total_cases': 'Total des cas',
        'most_active_service': 'Service le plus actif',
        'avg_ai_confidence': 'Confiance IA moyenne',
        'current_month_cases': 'Cas du mois',
        'cases_by_service': 'Cas par service',
        'top_diagnoses': 'Top diagnostics',
        'monthly_trend': 'Tendance mensuelle',
        'ai_confidence_by_service': 'Confiance IA par service',
        'detailed_statistics': 'Statistiques détaillées',
        'by_service': 'Par service',
        'by_diagnosis': 'Par diagnostic',
        'monthly_data': 'Données mensuelles',
        'medical_statistics': 'Statistiques médicales',
        'no_data_available': 'Aucune donnée disponible',
        'service': 'Service',
        'number_of_cases': 'Nombre de cas',
        'diagnosis': 'Diagnostic',
        'icd_code': 'Code CIM',
        'month': 'Mois',
        'confidence': 'Confiance',
        
        # Time periods
        'time_period': 'Période',
        'select_period': 'Sélectionner la période',
        'last_30_days': '30 derniers jours',
        'last_90_days': '90 derniers jours',
        'last_year': 'Dernière année',
        'all_time': 'Toute la période',
        
        # Advanced metrics
        'advanced_metrics': 'Métriques avancées',
        'diagnostic_diversity': 'Diversité diagnostique',
        'diagnostic_diversity_help': 'Nombre de diagnostics uniques par rapport au nombre total de cas',
        'diagnosis_concentration': 'Concentration diagnostique',
        'diagnosis_concentration_help': 'Pourcentage du diagnostic le plus fréquent',
        'active_services': 'Services actifs',
        'active_services_help': 'Nombre de services ayant des cas enregistrés',
        'activity_heatmap': 'Carte d\'activité',
        
        # Data export
        'data_export': 'Export des données',
        'export_statistics': 'Exporter les statistiques',
        'download_statistics': 'Télécharger les statistiques',
        'generate_report': 'Générer un rapport',
        'download_report': 'Télécharger le rapport',
        'export_cases': 'Exporter mes cas',
        'download_csv': 'Télécharger CSV',
        
        # Cases management
        'case_id': 'ID du cas',
        'date_created': 'Date de création',
        'no_cases_found': 'Aucun cas trouvé',
        
        # ICD codes
        'icd_codes_database': 'Base de données CIM',
        'search_codes': 'Rechercher des codes',
        'search_results': 'Résultats de recherche',
        'no_results_found': 'Aucun résultat trouvé',
        'all_icd_codes': 'Tous les codes CIM',
        'category': 'Catégorie',
        'keywords': 'Mots-clés',
        
        # Quality metrics
        'case_quality': 'Qualité du cas',
        'data_completeness': 'Complétude des données',
        'clinical_detail': 'Détail clinique',
        'risk_alignment': 'Alignement des risques',
        'quality_score': 'Score de qualité',
        
        # Error messages
        'error_occurred': 'Une erreur s\'est produite',
        'connection_error': 'Erreur de connexion',
        'validation_error': 'Erreur de validation',
        'processing_error': 'Erreur de traitement',
        
        # Success messages
        'operation_successful': 'Opération réussie',
        'data_saved': 'Données enregistrées',
        'analysis_completed': 'Analyse terminée',
        
        # Warnings
        'generic_term_warning': 'Attention: terme générique détecté',
        'low_confidence_warning': 'Attention: faible confiance IA',
        'incomplete_data_warning': 'Attention: données incomplètes',
        
        # Help text
        'help_clinical_presentation': 'Décrivez l\'état du patient à l\'admission avec les signes vitaux et examens',
        'help_symptoms_evolution': 'Décrivez comment les symptômes ont évolué jusqu\'au décès',
        'help_ai_confidence': 'Score de confiance de l\'IA dans sa prédiction (0-100%)',
        'help_icd_selection': 'Sélectionnez le code CIM-10 le plus approprié selon l\'analyse'
    }

def get_arabic_translations() -> dict:
    """Arabic translations."""
    return {
        # App metadata
        'app_title': 'مستشفى قسنطينة الجامعي - المساعد الطبي الذكي',
        'login_subtitle': 'توحيد أسباب الوفاة',
        'app_description': 'نظام ذكي لترميز التصنيف الدولي للأمراض',
        
        # Authentication
        'username': 'اسم المستخدم',
        'password': 'كلمة المرور',
        'login_button': 'تسجيل الدخول',
        'logout': 'تسجيل الخروج',
        'login_success': 'تم تسجيل الدخول بنجاح',
        'invalid_credentials': 'بيانات دخول خاطئة',
        'account_locked': 'الحساب مقفل بسبب عدة محاولات خاطئة',
        'contact_admin': 'اتصل بالمدير لإلغاء قفل حسابك',
        'session_expired': 'انتهت جلسة العمل - يرجى إعادة تسجيل الدخول',
        'fill_all_fields': 'يرجى ملء جميع الحقول',
        
        # Navigation
        'welcome': 'مرحباً',
        'role': 'الدور',
        'navigation': 'التنقل',
        'new_case': 'حالة جديدة',
        'dashboard': 'لوحة المعلومات',
        'statistics': 'الإحصائيات',
        'my_cases': 'حالاتي',
        'icd_codes': 'رموز التصنيف الدولي',
        
        # Medical form
        'new_medical_case': 'حالة طبية جديدة',
        'patient_age': 'عمر المريض',
        'patient_gender': 'جنس المريض',
        'male': 'ذكر',
        'female': 'أنثى',
        'admission_date': 'تاريخ الدخول',
        'death_date': 'تاريخ الوفاة',
        'medical_service': 'القسم الطبي',
        'comorbidities': 'الأمراض المصاحبة',
        'medical_details': 'التفاصيل الطبية',
        'clinical_presentation': 'العرض السريري',
        'clinical_presentation_placeholder': 'صف الحالة السريرية للمريض عند الدخول...',
        'symptoms_evolution': 'تطور الأعراض',
        'symptoms_placeholder': 'صف تطور الأعراض حتى الوفاة...',
        'current_diagnosis': 'التشخيص الحالي',
        'current_diagnosis_placeholder': 'التشخيص الذي وضعه الفريق الطبي',
        
        # AI Analysis
        'ai_analysis': 'تحليل الذكاء الاصطناعي',
        'use_ai_prediction': 'استخدام تحليل الذكاء الاصطناعي',
        'analyze_case': 'تحليل الحالة',
        'analyzing_case': 'جاري التحليل...',
        'analysis_complete': 'اكتمل التحليل',
        'ai_predictions': 'توقعات الذكاء الاصطناعي',
        'confidence_score': 'درجة الثقة',
        'reasoning': 'التبرير',
        'risk_factors': 'عوامل الخطر',
        'final_diagnosis': 'التشخيص النهائي',
        'select_diagnosis': 'اختر التشخيص',
        'doctor_notes': 'ملاحظات الطبيب',
        'save_case': 'حفظ الحالة',
        'case_saved': 'تم حفظ الحالة بنجاح',
        'download_report': 'تحميل التقرير',
        'save_error': 'خطأ في الحفظ',
        'ai_analysis_failed': 'فشل تحليل الذكاء الاصطناعي',
        'manual_icd_code': 'رمز التصنيف الدولي يدوياً',
        'manual_diagnosis': 'تشخيص يدوي',
        
        # Dashboard & Statistics
        'total_cases': 'إجمالي الحالات',
        'most_active_service': 'القسم الأكثر نشاطاً',
        'avg_ai_confidence': 'متوسط ثقة الذكاء الاصطناعي',
        'current_month_cases': 'حالات الشهر الحالي',
        'cases_by_service': 'الحالات حسب القسم',
        'top_diagnoses': 'أهم التشخيصات',
        'monthly_trend': 'الاتجاه الشهري',
        'ai_confidence_by_service': 'ثقة الذكاء الاصطناعي حسب القسم',
        'detailed_statistics': 'إحصائيات مفصلة',
        'by_service': 'حسب القسم',
        'by_diagnosis': 'حسب التشخيص',
        'monthly_data': 'البيانات الشهرية',
        'medical_statistics': 'الإحصائيات الطبية',
        'no_data_available': 'لا توجد بيانات متاحة',
        'service': 'القسم',
        'number_of_cases': 'عدد الحالات',
        'diagnosis': 'التشخيص',
        'icd_code': 'رمز التصنيف الدولي',
        'month': 'الشهر',
        'confidence': 'الثقة',
        
        # Time periods
        'time_period': 'الفترة الزمنية',
        'select_period': 'اختر الفترة',
        'last_30_days': 'آخر 30 يوماً',
        'last_90_days': 'آخر 90 يوماً',
        'last_year': 'العام الماضي',
        'all_time': 'كل الفترة',
        
        # Advanced metrics
        'advanced_metrics': 'مقاييس متقدمة',
        'diagnostic_diversity': 'تنوع التشخيص',
        'diagnostic_diversity_help': 'عدد التشخيصات الفريدة مقارنة بالعدد الإجمالي للحالات',
        'diagnosis_concentration': 'تركز التشخيص',
        'diagnosis_concentration_help': 'نسبة التشخيص الأكثر تكراراً',
        'active_services': 'الأقسام النشطة',
        'active_services_help': 'عدد الأقسام التي لديها حالات مسجلة',
        'activity_heatmap': 'خريطة النشاط',
        
        # Data export
        'data_export': 'تصدير البيانات',
        'export_statistics': 'تصدير الإحصائيات',
        'download_statistics': 'تحميل الإحصائيات',
        'generate_report': 'إنشاء تقرير',
        'download_report': 'تحميل التقرير',
        'export_cases': 'تصدير حالاتي',
        'download_csv': 'تحميل CSV',
        
        # Cases management
        'case_id': 'معرف الحالة',
        'date_created': 'تاريخ الإنشاء',
        'no_cases_found': 'لم يتم العثور على حالات',
        
        # ICD codes
        'icd_codes_database': 'قاعدة بيانات التصنيف الدولي',
        'search_codes': 'البحث في الرموز',
        'search_results': 'نتائج البحث',
        'no_results_found': 'لم يتم العثور على نتائج',
        'all_icd_codes': 'جميع رموز التصنيف الدولي',
        'category': 'الفئة',
        'keywords': 'الكلمات المفتاحية',
        
        # Quality metrics
        'case_quality': 'جودة الحالة',
        'data_completeness': 'اكتمال البيانات',
        'clinical_detail': 'التفاصيل السريرية',
        'risk_alignment': 'توافق المخاطر',
        'quality_score': 'درجة الجودة',
        
        # Error messages
        'error_occurred': 'حدث خطأ',
        'connection_error': 'خطأ في الاتصال',
        'validation_error': 'خطأ في التحقق',
        'processing_error': 'خطأ في المعالجة',
        
        # Success messages
        'operation_successful': 'تمت العملية بنجاح',
        'data_saved': 'تم حفظ البيانات',
        'analysis_completed': 'اكتمل التحليل',
        
        # Warnings
        'generic_term_warning': 'تحذير: تم اكتشاف مصطلح عام',
        'low_confidence_warning': 'تحذير: ثقة منخفضة في الذكاء الاصطناعي',
        'incomplete_data_warning': 'تحذير: بيانات غير مكتملة',
        
        # Help text
        'help_clinical_presentation': 'صف حالة المريض عند الدخول مع العلامات الحيوية والفحوصات',
        'help_symptoms_evolution': 'صف كيف تطورت الأعراض حتى الوفاة',
        'help_ai_confidence': 'درجة ثقة الذكاء الاصطناعي في توقعه (0-100%)',
        'help_icd_selection': 'اختر رمز التصنيف الدولي الأكثر ملاءمة وفقاً للتحليل'
    }

def set_language(language: str):
    """Set the current language (for session management)."""
    # This would typically be used with session state
    return language

def get_available_languages() -> dict:
    """Get available languages."""
    return {
        'fr': 'Français',
        'ar': 'العربية'
    }

def translate_medical_term(term: str, from_lang: str, to_lang: str) -> str:
    """Translate medical terms between languages."""
    # This is a simplified medical dictionary
    # In production, you would use a comprehensive medical terminology database
    
    medical_translations = {
        'fr_to_ar': {
            'arrêt cardiaque': 'السكتة القلبية',
            'infarctus': 'احتشاء عضلة القلب',
            'pneumonie': 'التهاب الرئة',
            'sepsis': 'تسمم الدم',
            'insuffisance cardiaque': 'قصور القلب',
            'AVC': 'السكتة الدماغية',
            'diabète': 'السكري',
            'hypertension': 'ارتفاع ضغط الدم',
            'cancer': 'السرطان',
            'BPCO': 'مرض الانسداد الرئوي المزمن'
        },
        'ar_to_fr': {
            'السكتة القلبية': 'arrêt cardiaque',
            'احتشاء عضلة القلب': 'infarctus',
            'التهاب الرئة': 'pneumonie',
            'تسمم الدم': 'sepsis',
            'قصور القلب': 'insuffisance cardiaque',
            'السكتة الدماغية': 'AVC',
            'السكري': 'diabète',
            'ارتفاع ضغط الدم': 'hypertension',
            'السرطان': 'cancer',
            'مرض الانسداد الرئوي المزمن': 'BPCO'
        }
    }
    
    translation_key = f"{from_lang}_to_{to_lang}"
    
    if translation_key in medical_translations:
        return medical_translations[translation_key].get(term.lower(), term)
    
    return term

def get_rtl_support(language: str) -> dict:
    """Get RTL (Right-to-Left) support configuration for Arabic."""
    if language == 'ar':
        return {
            'direction': 'rtl',
            'text_align': 'right',
            'font_family': 'Arial, "Segoe UI", Tahoma, sans-serif'
        }
    else:
        return {
            'direction': 'ltr',
            'text_align': 'left',
            'font_family': 'system-ui, -apple-system, sans-serif'
        }
