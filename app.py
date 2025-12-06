import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from model import predict_eligibility, get_eligibility_factors, load_model, retrain_model_with_new_data
from database import init_database, save_prediction, get_prediction_stats, get_daily_stats, get_ineligibility_reasons, save_training_data, get_training_data, get_training_data_count
from pdf_generator import generate_eligibility_certificate
from translations import t, TRANSLATIONS
import pandas as pd

st.set_page_config(
    page_title="Blood Donation Eligibility Predictor",
    page_icon="🩸",
    layout="wide"
)

if 'db_initialized' not in st.session_state:
    try:
        init_database()
        st.session_state.db_initialized = True
    except Exception as e:
        st.session_state.db_initialized = False

if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'last_prediction' not in st.session_state:
    st.session_state.last_prediction = None

st.markdown("""
<style>
    .main-header {
        color: #C41E3A;
        text-align: center;
        padding: 20px 0;
    }
    .eligible-box {
        background-color: #d4edda;
        border: 2px solid #28a745;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 20px 0;
    }
    .not-eligible-box {
        background-color: #f8d7da;
        border: 2px solid #dc3545;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 20px 0;
    }
    .info-box {
        background-color: #e7f3ff;
        border: 1px solid #b3d7ff;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
    .factor-pass {
        color: #28a745;
        padding: 5px 0;
    }
    .factor-fail {
        color: #dc3545;
        padding: 5px 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 10px 0;
    }
    .recommendation-box {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

lang_col1, lang_col2 = st.columns([6, 1])
with lang_col2:
    language = st.selectbox(
        "🌐",
        options=["en", "hi", "ta", "bn"],
        format_func=lambda x: {"en": "English", "hi": "हिंदी", "ta": "தமிழ்", "bn": "বাংলা"}[x],
        index=["en", "hi", "ta", "bn"].index(st.session_state.language) if st.session_state.language in ["en", "hi", "ta", "bn"] else 0,
        key="lang_select"
    )
    if language != st.session_state.language:
        st.session_state.language = language
        st.rerun()

tr = t(st.session_state.language)

st.markdown(f"<h1 class='main-header'>🩸 {tr('app_title')}</h1>", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([f"📋 {tr('predictor')}", f"📊 {tr('dashboard')}", f"🔧 {tr('retrain_model')}"])

with tab1:
    st.markdown(f"""
    <div class='info-box'>
    <strong>{tr('about_title')}</strong> {tr('about_text')}
    </div>
    """, unsafe_allow_html=True)

    load_model()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader(tr('personal_info'))
        age = st.number_input(tr('age'), min_value=1, max_value=100, value=25, help=tr('age_help'))
        weight = st.number_input(tr('weight'), min_value=20.0, max_value=200.0, value=70.0, step=0.5, help=tr('weight_help'))
        
        st.subheader(tr('blood_metrics'))
        hemoglobin = st.number_input(tr('hemoglobin'), min_value=5.0, max_value=20.0, value=14.0, step=0.1, help=tr('hemoglobin_help'))

    with col2:
        st.subheader(tr('vital_signs'))
        systolic_bp = st.number_input(tr('systolic_bp'), min_value=60, max_value=200, value=120, help=tr('systolic_bp_help'))
        diastolic_bp = st.number_input(tr('diastolic_bp'), min_value=40, max_value=130, value=80, help=tr('diastolic_bp_help'))
        pulse = st.number_input(tr('pulse'), min_value=40, max_value=150, value=72, help=tr('pulse_help'))
        temperature = st.number_input(tr('temperature'), min_value=95.0, max_value=105.0, value=98.6, step=0.1, help=tr('temperature_help'))

    st.subheader(tr('donation_history'))
    last_donation = st.slider(tr('last_donation'), min_value=0, max_value=24, value=6, help=tr('last_donation_help'))

    st.markdown("---")

    if st.button(tr('check_eligibility'), type="primary", use_container_width=True):
        prediction, probability = predict_eligibility(
            age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation
        )
        
        issues, passed = get_eligibility_factors(
            age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation
        )
        
        if len(issues) > 0:
            prediction = 0
            probability = [probability[0], 0.0]
        
        is_eligible = prediction == 1 and len(issues) == 0
        
        try:
            prediction_id = save_prediction(
                age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation,
                is_eligible, probability[1]
            )
        except Exception:
            prediction_id = None
        
        st.session_state.last_prediction = {
            'prediction': 1 if is_eligible else 0,
            'probability': probability,
            'issues': issues,
            'passed': passed,
            'prediction_id': prediction_id,
            'is_eligible': is_eligible,
            'donor_info': {
                'age': age,
                'weight': weight,
                'hemoglobin': hemoglobin,
                'systolic_bp': systolic_bp,
                'diastolic_bp': diastolic_bp,
                'pulse': pulse,
                'temperature': temperature,
                'last_donation': last_donation,
                'confidence': probability[1]
            }
        }
        
        st.markdown("---")
        st.subheader(tr('prediction_results'))
        
        if is_eligible:
            st.markdown(f"""
            <div class='eligible-box'>
                <h2 style='color: #28a745; margin: 0;'>✅ {tr('eligible_title')}</h2>
                <p style='font-size: 18px; margin-top: 10px;'>{tr('confidence')}: {probability[1]*100:.1f}%</p>
            </div>
            """, unsafe_allow_html=True)
            st.balloons()
        else:
            st.markdown(f"""
            <div class='not-eligible-box'>
                <h2 style='color: #dc3545; margin: 0;'>❌ {tr('not_eligible_title')}</h2>
                <p style='font-size: 18px; margin-top: 10px;'>{tr('review_issues')}</p>
            </div>
            """, unsafe_allow_html=True)
        
        col_result1, col_result2 = st.columns(2)
        
        with col_result1:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=probability[1] * 100,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': tr('eligibility_score'), 'font': {'size': 20}},
                gauge={
                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                    'bar': {'color': "#28a745" if is_eligible else "#dc3545"},
                    'bgcolor': "white",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 50], 'color': '#ffcccc'},
                        {'range': [50, 75], 'color': '#ffffcc'},
                        {'range': [75, 100], 'color': '#ccffcc'}
                    ],
                    'threshold': {
                        'line': {'color': "black", 'width': 4},
                        'thickness': 0.75,
                        'value': 50
                    }
                }
            ))
            fig.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig, use_container_width=True)
        
        with col_result2:
            st.markdown(f"#### {tr('eligibility_factors')}")
            
            if issues:
                st.markdown(f"**{tr('issues_found')}**")
                for factor, message in issues:
                    st.markdown(f"<p class='factor-fail'>❌ <strong>{factor}:</strong> {message}</p>", unsafe_allow_html=True)
            
            if passed:
                with st.expander(tr('passed_criteria'), expanded=len(issues) == 0):
                    for factor, message in passed:
                        st.markdown(f"<p class='factor-pass'>✅ <strong>{factor}:</strong> {message}</p>", unsafe_allow_html=True)
        
        if issues:
            st.markdown("---")
            st.subheader(f"📋 {tr('detailed_report')}")
            st.markdown(f"#### {tr('recommendations')}")
            
            st.markdown("<div class='recommendation-box'>", unsafe_allow_html=True)
            for factor, _ in issues:
                if factor == "Age":
                    if age < 18:
                        st.markdown(f"• {tr('recommendation_age_young')}")
                    else:
                        st.markdown(f"• {tr('recommendation_age_old')}")
                elif factor == "Weight":
                    st.markdown(f"• {tr('recommendation_weight')}")
                elif factor == "Hemoglobin":
                    st.markdown(f"• {tr('recommendation_hemoglobin')}")
                elif factor == "Systolic BP":
                    if systolic_bp < 90:
                        st.markdown(f"• {tr('recommendation_systolic_low')}")
                    else:
                        st.markdown(f"• {tr('recommendation_systolic_high')}")
                elif factor == "Diastolic BP":
                    if diastolic_bp < 60:
                        st.markdown(f"• {tr('recommendation_diastolic_low')}")
                    else:
                        st.markdown(f"• {tr('recommendation_diastolic_high')}")
                elif factor == "Pulse":
                    if pulse < 60:
                        st.markdown(f"• {tr('recommendation_pulse_low')}")
                    else:
                        st.markdown(f"• {tr('recommendation_pulse_high')}")
                elif factor == "Temperature":
                    if temperature < 96.5:
                        st.markdown(f"• {tr('recommendation_temp_low')}")
                    else:
                        st.markdown(f"• {tr('recommendation_temp_high')}")
                elif factor == "Last Donation":
                    st.markdown(f"• {tr('recommendation_donation_interval')}")
            st.markdown("</div>", unsafe_allow_html=True)
        
        if is_eligible:
            st.markdown("---")
            try:
                pdf_data = generate_eligibility_certificate(
                    st.session_state.last_prediction['donor_info'],
                    st.session_state.last_prediction['prediction_id']
                )
                st.download_button(
                    label=f"📄 {tr('download_certificate')}",
                    data=pdf_data,
                    file_name=f"blood_donation_certificate_{prediction_id or 'eligible'}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Could not generate certificate: {str(e)}")

    st.markdown("---")
    with st.expander(f"ℹ️ {tr('guidelines_title')}"):
        st.markdown(f"""
        ### {tr('general_requirements')}
        
        | Criteria | Requirement |
        |----------|-------------|
        | **Age** | 18-65 years old |
        | **Weight** | At least 50 kg (110 lbs) |
        | **Hemoglobin** | At least 12.5 g/dL |
        | **Blood Pressure** | Systolic: 90-160 mmHg, Diastolic: 60-100 mmHg |
        | **Pulse** | 60-100 beats per minute |
        | **Temperature** | 96.5-99.5°F (35.8-37.5°C) |
        | **Donation Interval** | At least 3 months (12 weeks) between donations |
        
        ### {tr('additional_considerations')}
        - You should feel healthy and well on the day of donation
        - You should have had adequate sleep the night before
        - You should eat a healthy meal before donating
        - Stay hydrated before and after donation
        - Avoid strenuous physical activity for 24 hours after donation
        
        ### {tr('temporary_deferrals')}
        - Recent tattoos or piercings (wait 3-12 months)
        - Recent travel to certain areas
        - Certain medications
        - Recent illness or infection
        
        *Note: This tool provides a preliminary assessment. Final eligibility is determined by medical professionals at the donation center.*
        """)

    st.markdown("---")
    st.markdown(f"""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>{tr('disclaimer')}</p>
        <p>{tr('consult_professionals')}</p>
    </div>
    """, unsafe_allow_html=True)

with tab2:
    st.subheader(f"📊 {tr('dashboard')}")
    
    try:
        stats = get_prediction_stats()
        
        if stats and stats.get('total_predictions') and stats['total_predictions'] > 0:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(tr('total_predictions'), int(stats['total_predictions']))
            
            with col2:
                st.metric(tr('eligible_donors'), int(stats['eligible_count'] or 0))
            
            with col3:
                st.metric(tr('ineligible_donors'), int(stats['not_eligible_count'] or 0))
            
            with col4:
                rate = (stats['eligible_count'] / stats['total_predictions'] * 100) if stats['total_predictions'] > 0 else 0
                st.metric(tr('eligibility_rate'), f"{rate:.1f}%")
            
            st.markdown("---")
            
            daily_stats = get_daily_stats()
            
            if daily_stats:
                st.subheader(tr('daily_trends'))
                
                df_daily = pd.DataFrame(daily_stats)
                df_daily['date'] = pd.to_datetime(df_daily['date'])
                df_daily = df_daily.sort_values('date')
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df_daily['date'],
                    y=df_daily['eligible'],
                    mode='lines+markers',
                    name='Eligible',
                    line=dict(color='#28a745', width=2),
                    marker=dict(size=8)
                ))
                fig.add_trace(go.Scatter(
                    x=df_daily['date'],
                    y=df_daily['not_eligible'],
                    mode='lines+markers',
                    name='Not Eligible',
                    line=dict(color='#dc3545', width=2),
                    marker=dict(size=8)
                ))
                fig.update_layout(
                    xaxis_title='Date',
                    yaxis_title='Number of Predictions',
                    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            
            reasons = get_ineligibility_reasons()
            
            if reasons:
                st.subheader(tr('common_issues'))
                
                reason_data = {
                    'Reason': ['Age', 'Weight', 'Hemoglobin', 'Systolic BP', 'Diastolic BP', 'Pulse', 'Temperature', 'Donation Interval'],
                    'Count': [
                        reasons.get('age_issues') or 0,
                        reasons.get('weight_issues') or 0,
                        reasons.get('hemoglobin_issues') or 0,
                        reasons.get('systolic_issues') or 0,
                        reasons.get('diastolic_issues') or 0,
                        reasons.get('pulse_issues') or 0,
                        reasons.get('temp_issues') or 0,
                        reasons.get('donation_interval_issues') or 0
                    ]
                }
                df_reasons = pd.DataFrame(reason_data)
                df_reasons = df_reasons[df_reasons['Count'] > 0].sort_values('Count', ascending=True)
                
                if not df_reasons.empty:
                    fig = px.bar(
                        df_reasons,
                        x='Count',
                        y='Reason',
                        orientation='h',
                        color='Count',
                        color_continuous_scale=['#ffcccc', '#dc3545']
                    )
                    fig.update_layout(
                        showlegend=False,
                        height=300,
                        yaxis_title='',
                        xaxis_title='Number of Cases'
                    )
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(tr('no_data'))
            
    except Exception as e:
        st.info(tr('no_data'))

with tab3:
    st.subheader(f"🔧 {tr('retrain_title')}")
    st.markdown(f"*{tr('retrain_description')}*")
    
    st.markdown("---")
    st.subheader(tr('add_training_data'))
    
    train_col1, train_col2 = st.columns(2)
    
    with train_col1:
        train_age = st.number_input(tr('age'), min_value=1, max_value=100, value=30, key="train_age")
        train_weight = st.number_input(tr('weight'), min_value=20.0, max_value=200.0, value=65.0, step=0.5, key="train_weight")
        train_hemoglobin = st.number_input(tr('hemoglobin'), min_value=5.0, max_value=20.0, value=13.5, step=0.1, key="train_hemoglobin")
        train_systolic = st.number_input(tr('systolic_bp'), min_value=60, max_value=200, value=115, key="train_systolic")
    
    with train_col2:
        train_diastolic = st.number_input(tr('diastolic_bp'), min_value=40, max_value=130, value=75, key="train_diastolic")
        train_pulse = st.number_input(tr('pulse'), min_value=40, max_value=150, value=70, key="train_pulse")
        train_temperature = st.number_input(tr('temperature'), min_value=95.0, max_value=105.0, value=98.4, step=0.1, key="train_temperature")
        train_last_donation = st.number_input(tr('last_donation'), min_value=0, max_value=24, value=4, key="train_last_donation")
    
    st.subheader(tr('eligibility_status'))
    is_eligible = st.radio(
        "",
        options=[True, False],
        format_func=lambda x: tr('verified_eligible') if x else tr('verified_not_eligible'),
        horizontal=True
    )
    
    if st.button(tr('submit_training_data'), type="primary"):
        try:
            save_training_data(
                train_age, train_weight, train_hemoglobin, train_systolic,
                train_diastolic, train_pulse, train_temperature, train_last_donation,
                is_eligible, verified=True
            )
            st.success(tr('training_data_added'))
        except Exception as e:
            st.error(f"Error saving training data: {str(e)}")
    
    st.markdown("---")
    
    try:
        training_count = get_training_data_count()
        st.metric(tr('current_training_samples'), training_count)
        
        if training_count >= 10:
            if st.button(tr('retrain_model_btn'), type="secondary"):
                try:
                    training_data = get_training_data(verified_only=True)
                    model, samples_used = retrain_model_with_new_data(training_data)
                    st.success(f"{tr('model_retrained')} ({samples_used} samples used)")
                except Exception as e:
                    st.error(f"Error retraining model: {str(e)}")
        else:
            st.info(tr('min_samples_needed'))
    except Exception as e:
        st.info(tr('min_samples_needed'))
