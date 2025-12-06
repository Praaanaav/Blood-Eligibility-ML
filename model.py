import numpy as np
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

def create_training_data():
    """Create synthetic training data based on blood donation eligibility criteria."""
    np.random.seed(42)
    n_samples = 1000
    
    age = np.random.randint(16, 70, n_samples)
    weight = np.random.uniform(40, 120, n_samples)
    hemoglobin = np.random.uniform(10, 18, n_samples)
    systolic_bp = np.random.randint(80, 180, n_samples)
    diastolic_bp = np.random.randint(50, 110, n_samples)
    pulse = np.random.randint(50, 120, n_samples)
    temperature = np.random.uniform(96.0, 100.5, n_samples)
    last_donation_months = np.random.randint(0, 24, n_samples)
    
    eligible = np.ones(n_samples, dtype=int)
    
    eligible[(age < 18) | (age > 65)] = 0
    eligible[weight < 50] = 0
    eligible[hemoglobin < 12.5] = 0
    eligible[(systolic_bp < 90) | (systolic_bp > 160)] = 0
    eligible[(diastolic_bp < 60) | (diastolic_bp > 100)] = 0
    eligible[(pulse < 60) | (pulse > 100)] = 0
    eligible[(temperature < 96.5) | (temperature > 99.5)] = 0
    eligible[last_donation_months < 3] = 0
    
    X = np.column_stack([age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months])
    y = eligible
    
    return X, y

def train_model():
    """Train and save the blood donation eligibility model."""
    X, y = create_training_data()
    
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X, y)
    
    with open('blood_donation_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    return model

def load_model():
    """Load the trained model, or train a new one if not exists."""
    model_path = 'blood_donation_model.pkl'
    
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
    else:
        model = train_model()
    
    return model

def predict_eligibility(age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months):
    """Predict blood donation eligibility."""
    model = load_model()
    
    features = np.array([[age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months]])
    
    prediction = model.predict(features)[0]
    probability = model.predict_proba(features)[0]
    
    return prediction, probability

def get_eligibility_factors(age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months):
    """Check individual eligibility factors and return issues."""
    issues = []
    passed = []
    
    if age < 18:
        issues.append(("Age", f"Must be at least 18 years old (current: {age})"))
    elif age > 65:
        issues.append(("Age", f"Must be 65 years or younger (current: {age})"))
    else:
        passed.append(("Age", f"{age} years - within acceptable range (18-65)"))
    
    if weight < 50:
        issues.append(("Weight", f"Must weigh at least 50 kg (current: {weight:.1f} kg)"))
    else:
        passed.append(("Weight", f"{weight:.1f} kg - meets minimum requirement (50+ kg)"))
    
    if hemoglobin < 12.5:
        issues.append(("Hemoglobin", f"Must be at least 12.5 g/dL (current: {hemoglobin:.1f} g/dL)"))
    else:
        passed.append(("Hemoglobin", f"{hemoglobin:.1f} g/dL - meets minimum requirement (12.5+ g/dL)"))
    
    if systolic_bp < 90:
        issues.append(("Systolic BP", f"Must be at least 90 mmHg (current: {systolic_bp})"))
    elif systolic_bp > 160:
        issues.append(("Systolic BP", f"Must be 160 mmHg or lower (current: {systolic_bp})"))
    else:
        passed.append(("Systolic BP", f"{systolic_bp} mmHg - within acceptable range (90-160)"))
    
    if diastolic_bp < 60:
        issues.append(("Diastolic BP", f"Must be at least 60 mmHg (current: {diastolic_bp})"))
    elif diastolic_bp > 100:
        issues.append(("Diastolic BP", f"Must be 100 mmHg or lower (current: {diastolic_bp})"))
    else:
        passed.append(("Diastolic BP", f"{diastolic_bp} mmHg - within acceptable range (60-100)"))
    
    if pulse < 60:
        issues.append(("Pulse", f"Must be at least 60 bpm (current: {pulse})"))
    elif pulse > 100:
        issues.append(("Pulse", f"Must be 100 bpm or lower (current: {pulse})"))
    else:
        passed.append(("Pulse", f"{pulse} bpm - within acceptable range (60-100)"))
    
    if temperature < 96.5:
        issues.append(("Temperature", f"Must be at least 96.5°F (current: {temperature:.1f}°F)"))
    elif temperature > 99.5:
        issues.append(("Temperature", f"Must be 99.5°F or lower (current: {temperature:.1f}°F)"))
    else:
        passed.append(("Temperature", f"{temperature:.1f}°F - within acceptable range (96.5-99.5)"))
    
    if last_donation_months < 3:
        issues.append(("Last Donation", f"Must wait at least 3 months since last donation (current: {last_donation_months} months)"))
    else:
        passed.append(("Last Donation", f"{last_donation_months} months ago - meets minimum wait period (3+ months)"))
    
    return issues, passed

def retrain_model_with_new_data(training_data):
    """Retrain the model with additional verified data."""
    X_original, y_original = create_training_data()
    
    if training_data and len(training_data) > 0:
        new_features = []
        new_labels = []
        
        for record in training_data:
            features = [
                record['age'],
                record['weight'],
                record['hemoglobin'],
                record['systolic_bp'],
                record['diastolic_bp'],
                record['pulse'],
                record['temperature'],
                record['last_donation_months']
            ]
            new_features.append(features)
            new_labels.append(1 if record['is_eligible'] else 0)
        
        X_new = np.array(new_features)
        y_new = np.array(new_labels)
        
        X_combined = np.vstack([X_original, X_new])
        y_combined = np.concatenate([y_original, y_new])
    else:
        X_combined = X_original
        y_combined = y_original
    
    model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    model.fit(X_combined, y_combined)
    
    with open('blood_donation_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    return model, len(training_data) if training_data else 0
