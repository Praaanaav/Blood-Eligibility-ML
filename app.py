import streamlit as st
import plotly.graph_objects as go
from model import predict_eligibility, get_eligibility_factors, load_model

st.set_page_config(
    page_title="Blood Donation Eligibility Predictor",
    page_icon="🩸",
    layout="wide"
)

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
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='main-header'>🩸 Blood Donation Eligibility Predictor</h1>", unsafe_allow_html=True)

st.markdown("""
<div class='info-box'>
<strong>About This Tool:</strong> This application uses machine learning to predict whether you are eligible to donate blood 
based on standard medical criteria. Please enter your health information below to check your eligibility.
</div>
""", unsafe_allow_html=True)

load_model()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Personal Information")
    age = st.number_input("Age (years)", min_value=1, max_value=100, value=25, help="You must be between 18-65 years old to donate")
    weight = st.number_input("Weight (kg)", min_value=20.0, max_value=200.0, value=70.0, step=0.5, help="You must weigh at least 50 kg to donate")
    
    st.subheader("Blood Metrics")
    hemoglobin = st.number_input("Hemoglobin Level (g/dL)", min_value=5.0, max_value=20.0, value=14.0, step=0.1, help="Hemoglobin must be at least 12.5 g/dL")

with col2:
    st.subheader("Vital Signs")
    systolic_bp = st.number_input("Systolic Blood Pressure (mmHg)", min_value=60, max_value=200, value=120, help="Should be between 90-160 mmHg")
    diastolic_bp = st.number_input("Diastolic Blood Pressure (mmHg)", min_value=40, max_value=130, value=80, help="Should be between 60-100 mmHg")
    pulse = st.number_input("Pulse Rate (bpm)", min_value=40, max_value=150, value=72, help="Should be between 60-100 bpm")
    temperature = st.number_input("Body Temperature (°F)", min_value=95.0, max_value=105.0, value=98.6, step=0.1, help="Should be between 96.5-99.5°F")

st.subheader("Donation History")
last_donation = st.slider("Months since last blood donation", min_value=0, max_value=24, value=6, help="Must wait at least 3 months between donations")

st.markdown("---")

if st.button("Check Eligibility", type="primary", use_container_width=True):
    prediction, probability = predict_eligibility(
        age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation
    )
    
    issues, passed = get_eligibility_factors(
        age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation
    )
    
    st.markdown("---")
    st.subheader("Prediction Results")
    
    if prediction == 1:
        st.markdown(f"""
        <div class='eligible-box'>
            <h2 style='color: #28a745; margin: 0;'>✅ You Are ELIGIBLE to Donate Blood!</h2>
            <p style='font-size: 18px; margin-top: 10px;'>Confidence: {probability[1]*100:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
        st.balloons()
    else:
        st.markdown(f"""
        <div class='not-eligible-box'>
            <h2 style='color: #dc3545; margin: 0;'>❌ You Are NOT ELIGIBLE to Donate Blood</h2>
            <p style='font-size: 18px; margin-top: 10px;'>Please review the issues below</p>
        </div>
        """, unsafe_allow_html=True)
    
    col_result1, col_result2 = st.columns(2)
    
    with col_result1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=probability[1] * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Eligibility Score", 'font': {'size': 20}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': "#28a745" if prediction == 1 else "#dc3545"},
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
        st.markdown("#### Eligibility Factors")
        
        if issues:
            st.markdown("**Issues Found:**")
            for factor, message in issues:
                st.markdown(f"<p class='factor-fail'>❌ <strong>{factor}:</strong> {message}</p>", unsafe_allow_html=True)
        
        if passed:
            with st.expander("View Passed Criteria", expanded=len(issues) == 0):
                for factor, message in passed:
                    st.markdown(f"<p class='factor-pass'>✅ <strong>{factor}:</strong> {message}</p>", unsafe_allow_html=True)

st.markdown("---")
with st.expander("ℹ️ Blood Donation Guidelines & Requirements"):
    st.markdown("""
    ### General Eligibility Requirements
    
    | Criteria | Requirement |
    |----------|-------------|
    | **Age** | 18-65 years old |
    | **Weight** | At least 50 kg (110 lbs) |
    | **Hemoglobin** | At least 12.5 g/dL |
    | **Blood Pressure** | Systolic: 90-160 mmHg, Diastolic: 60-100 mmHg |
    | **Pulse** | 60-100 beats per minute |
    | **Temperature** | 96.5-99.5°F (35.8-37.5°C) |
    | **Donation Interval** | At least 3 months (12 weeks) between donations |
    
    ### Additional Considerations
    - You should feel healthy and well on the day of donation
    - You should have had adequate sleep the night before
    - You should eat a healthy meal before donating
    - Stay hydrated before and after donation
    - Avoid strenuous physical activity for 24 hours after donation
    
    ### Temporary Deferrals
    - Recent tattoos or piercings (wait 3-12 months)
    - Recent travel to certain areas
    - Certain medications
    - Recent illness or infection
    
    *Note: This tool provides a preliminary assessment. Final eligibility is determined by medical professionals at the donation center.*
    """)

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>This tool is for informational purposes only and does not replace professional medical advice.</p>
    <p>Always consult with healthcare professionals at your local blood donation center.</p>
</div>
""", unsafe_allow_html=True)
