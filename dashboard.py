import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
from database import get_statistics
from translations import get_translations

def render_dashboard(user_id, language):
    """Render the main dashboard with medical statistics."""
    t = get_translations(language)
    
    # Get statistics
    stats = get_statistics()
    
    if stats['total_cases'] == 0:
        st.info(t['no_data_available'])
        return
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label=t['total_cases'],
            value=stats['total_cases'],
            delta=None
        )
    
    with col2:
        if not stats['cases_by_service'].empty:
            most_active_service = stats['cases_by_service'].iloc[0]['service']
            st.metric(
                label=t['most_active_service'],
                value=most_active_service,
                delta=f"{stats['cases_by_service'].iloc[0]['count']} cas"
            )
    
    with col3:
        if not stats['confidence_by_service'].empty:
            avg_confidence = stats['confidence_by_service']['avg_confidence'].mean()
            st.metric(
                label=t['avg_ai_confidence'],
                value=f"{avg_confidence:.1%}",
                delta=None
            )
    
    with col4:
        if not stats['monthly_trend'].empty:
            current_month_cases = stats['monthly_trend'].iloc[-1]['count']
            if len(stats['monthly_trend']) > 1:
                prev_month_cases = stats['monthly_trend'].iloc[-2]['count']
                delta = current_month_cases - prev_month_cases
            else:
                delta = None
            
            st.metric(
                label=t['current_month_cases'],
                value=current_month_cases,
                delta=delta
            )
    
    st.markdown("---")
    
    # Charts row 1
    col1, col2 = st.columns(2)
    
    with col1:
        if not stats['cases_by_service'].empty:
            st.subheader(t['cases_by_service'])
            fig_service = px.pie(
                stats['cases_by_service'],
                values='count',
                names='service',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_service.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_service, use_container_width=True)
    
    with col2:
        if not stats['cases_by_icd'].empty:
            st.subheader(t['top_diagnoses'])
            fig_icd = px.bar(
                stats['cases_by_icd'].head(8),
                x='count',
                y='final_icd_code',
                orientation='h',
                color='count',
                color_continuous_scale='viridis',
                hover_data=['final_diagnosis']
            )
            fig_icd.update_layout(
                yaxis={'categoryorder': 'total ascending'},
                showlegend=False
            )
            st.plotly_chart(fig_icd, use_container_width=True)
    
    # Charts row 2
    col1, col2 = st.columns(2)
    
    with col1:
        if not stats['monthly_trend'].empty:
            st.subheader(t['monthly_trend'])
            fig_trend = px.line(
                stats['monthly_trend'],
                x='month',
                y='count',
                markers=True,
                line_shape='spline'
            )
            fig_trend.update_traces(
                line=dict(color='#FF6B6B', width=3),
                marker=dict(size=8, color='#FF6B6B')
            )
            fig_trend.update_layout(
                xaxis_title=t['month'],
                yaxis_title=t['number_of_cases']
            )
            st.plotly_chart(fig_trend, use_container_width=True)
    
    with col2:
        if not stats['confidence_by_service'].empty:
            st.subheader(t['ai_confidence_by_service'])
            
            # Create bubble chart
            fig_confidence = go.Figure()
            
            for _, row in stats['confidence_by_service'].iterrows():
                fig_confidence.add_trace(go.Scatter(
                    x=[row['service']],
                    y=[row['avg_confidence']],
                    mode='markers',
                    marker=dict(
                        size=row['count'] * 2,  # Bubble size based on case count
                        color=row['avg_confidence'],
                        colorscale='viridis',
                        showscale=True,
                        colorbar=dict(title=t['confidence'])
                    ),
                    text=f"{row['service']}<br>{row['count']} cas<br>{row['avg_confidence']:.1%}",
                    hoverinfo='text',
                    name=row['service']
                ))
            
            fig_confidence.update_layout(
                xaxis_title=t['medical_service'],
                yaxis_title=t['avg_confidence'],
                showlegend=False
            )
            st.plotly_chart(fig_confidence, use_container_width=True)
    
    # Detailed statistics table
    st.markdown("---")
    st.subheader(t['detailed_statistics'])
    
    # Create detailed view tabs
    tab1, tab2, tab3 = st.tabs([t['by_service'], t['by_diagnosis'], t['monthly_data']])
    
    with tab1:
        if not stats['cases_by_service'].empty:
            service_stats = stats['cases_by_service'].copy()
            service_stats.columns = [t['service'], t['number_of_cases']]
            st.dataframe(service_stats, use_container_width=True)
    
    with tab2:
        if not stats['cases_by_icd'].empty:
            icd_stats = stats['cases_by_icd'].copy()
            icd_stats.columns = [t['icd_code'], t['diagnosis'], t['number_of_cases']]
            st.dataframe(icd_stats, use_container_width=True)
    
    with tab3:
        if not stats['monthly_trend'].empty:
            trend_stats = stats['monthly_trend'].copy()
            trend_stats.columns = [t['month'], t['number_of_cases']]
            st.dataframe(trend_stats, use_container_width=True)

def render_statistics(language):
    """Render detailed statistics page."""
    t = get_translations(language)
    
    stats = get_statistics()
    
    if stats['total_cases'] == 0:
        st.info(t['no_data_available'])
        return
    
    # Time period selector
    st.sidebar.subheader(t['time_period'])
    
    time_period = st.sidebar.selectbox(
        t['select_period'],
        [t['last_30_days'], t['last_90_days'], t['last_year'], t['all_time']]
    )
    
    # Advanced metrics
    st.subheader(t['advanced_metrics'])
    
    if not stats['cases_by_icd'].empty and not stats['cases_by_service'].empty:
        # Calculate diagnostic diversity
        total_unique_diagnoses = len(stats['cases_by_icd'])
        total_cases = stats['total_cases']
        diagnostic_diversity = total_unique_diagnoses / total_cases if total_cases > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label=t['diagnostic_diversity'],
                value=f"{diagnostic_diversity:.2f}",
                help=t['diagnostic_diversity_help']
            )
        
        with col2:
            most_common_diagnosis = stats['cases_by_icd'].iloc[0]
            diagnosis_concentration = most_common_diagnosis['count'] / total_cases
            st.metric(
                label=t['diagnosis_concentration'],
                value=f"{diagnosis_concentration:.1%}",
                help=t['diagnosis_concentration_help']
            )
        
        with col3:
            services_count = len(stats['cases_by_service'])
            st.metric(
                label=t['active_services'],
                value=services_count,
                help=t['active_services_help']
            )
    
    # Heatmap of cases by service and time
    st.subheader(t['activity_heatmap'])
    
    # This would require more detailed data aggregation
    # For now, show a simple correlation matrix if we have enough data
    if not stats['confidence_by_service'].empty:
        correlation_data = stats['confidence_by_service'].set_index('service')[['avg_confidence', 'count']]
        
        if len(correlation_data) > 1:
            fig_heatmap = px.imshow(
                correlation_data.corr(),
                text_auto=True,
                aspect="auto",
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Export functionality
    st.subheader(t['data_export'])
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button(t['export_statistics']):
            # Combine all statistics into a comprehensive report
            export_data = create_statistics_export(stats, language)
            st.download_button(
                label=t['download_statistics'],
                data=export_data,
                file_name=f"statistiques_chu_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button(t['generate_report']):
            # Generate a comprehensive PDF report
            report_data = generate_medical_report(stats, language)
            st.download_button(
                label=t['download_report'],
                data=report_data,
                file_name=f"rapport_medical_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf"
            )

def create_statistics_export(stats, language):
    """Create a CSV export of statistics."""
    t = get_translations(language)
    
    export_sections = []
    
    # Cases by service
    if not stats['cases_by_service'].empty:
        service_section = stats['cases_by_service'].copy()
        service_section['Section'] = t['cases_by_service']
        export_sections.append(service_section)
    
    # Cases by ICD
    if not stats['cases_by_icd'].empty:
        icd_section = stats['cases_by_icd'].copy()
        icd_section['Section'] = t['cases_by_diagnosis']
        export_sections.append(icd_section)
    
    # Monthly trend
    if not stats['monthly_trend'].empty:
        trend_section = stats['monthly_trend'].copy()
        trend_section['Section'] = t['monthly_trend']
        export_sections.append(trend_section)
    
    # Combine all sections
    if export_sections:
        combined_df = pd.concat(export_sections, ignore_index=True)
        return combined_df.to_csv(index=False)
    
    return ""

def generate_medical_report(stats, language):
    """Generate a comprehensive medical report (placeholder for PDF generation)."""
    t = get_translations(language)
    
    # This is a simplified text report
    # In production, you would use a proper PDF generation library
    report_content = f"""
RAPPORT MÉDICAL - CHU CONSTANTINE
================================
Date de génération: {datetime.now().strftime('%d/%m/%Y %H:%M')}

STATISTIQUES GÉNÉRALES
======================
Nombre total de cas: {stats['total_cases']}

RÉPARTITION PAR SERVICE
======================
"""
    
    if not stats['cases_by_service'].empty:
        for _, row in stats['cases_by_service'].iterrows():
            report_content += f"- {row['service']}: {row['count']} cas\n"
    
    report_content += f"""

TOP 10 DIAGNOSTICS
==================
"""
    
    if not stats['cases_by_icd'].empty:
        for _, row in stats['cases_by_icd'].head(10).iterrows():
            report_content += f"- {row['final_icd_code']}: {row['final_diagnosis']} ({row['count']} cas)\n"
    
    return report_content
