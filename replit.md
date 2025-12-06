# Blood Donation Eligibility Predictor

## Overview

This is a machine learning-powered web application that predicts blood donation eligibility based on health metrics. The system uses a Random Forest classifier trained on synthetic data reflecting real blood donation criteria, and provides an interactive Streamlit interface for users to input their health information and receive instant eligibility predictions with detailed factor analysis.

## Key Features

- **ML-Powered Prediction**: Random Forest classifier predicts eligibility based on 8 health metrics
- **Rule-Based Validation**: Ensures predictions follow medical eligibility guidelines
- **Multi-Language Support**: Available in English, Spanish, and French
- **PDF Certificate**: Eligible donors can download a certificate
- **Analytics Dashboard**: View prediction statistics and trends
- **Model Retraining**: Add verified donor data to improve predictions
- **PostgreSQL Database**: Stores predictions and training data for persistence

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Problem**: Need an accessible, user-friendly interface for health data input and eligibility prediction
**Solution**: Streamlit web framework with custom CSS styling
**Rationale**: Streamlit provides rapid development of data-focused web applications with minimal frontend code. Custom CSS styling creates a medical/healthcare appropriate visual design with color-coded eligibility results (green for eligible, red for not eligible).

Key design patterns:
- Component-based UI with information boxes and styled containers
- Responsive layout using Streamlit's wide layout mode
- Visual feedback through color-coded eligibility status displays
- Healthcare-themed branding (red color scheme, blood drop emoji)

### Backend Architecture

**Problem**: Need to evaluate complex blood donation eligibility criteria
**Solution**: Machine learning model (Random Forest) for eligibility prediction
**Alternatives considered**: Rule-based system with simple if/else logic
**Rationale**: Machine learning approach provides:
- Flexibility to handle edge cases and multiple interacting factors
- Ability to learn patterns from training data
- Easy extensibility for additional features
- Probabilistic confidence scoring

Key architectural components:
- **Model training**: Synthetic data generation based on medical eligibility rules
- **Prediction engine**: Scikit-learn Random Forest classifier
- **Feature analysis**: `get_eligibility_factors()` function for explaining predictions
- **Model persistence**: Pickle serialization for saving/loading trained models

Training data simulation includes 8 key features:
1. Age (16-70 years)
2. Weight (40-120 kg)
3. Hemoglobin levels (10-18 g/dL)
4. Systolic blood pressure (80-180 mmHg)
5. Diastolic blood pressure (50-110 mmHg)
6. Pulse rate (50-120 bpm)
7. Body temperature (96.0-100.5°F)
8. Months since last donation (0-24 months)

Eligibility rules embedded in training data:
- Age: 18-65 years
- Weight: ≥50 kg
- Hemoglobin: ≥12.5 g/dL
- Systolic BP: 90-160 mmHg
- Diastolic BP: 60-100 mmHg
- Pulse: 60-100 bpm
- Temperature: 96.5-99.5°F
- Last donation: ≥3 months ago

### Data Storage

**Problem**: Need to persist trained machine learning model
**Solution**: Local file-based storage using pickle serialization
**Rationale**: 
- Model is relatively small and doesn't change frequently
- No need for database overhead
- Simple deployment without external dependencies
- Fast loading times

Model storage:
- File: `blood_donation_model.pkl`
- Format: Python pickle
- Location: Application root directory

### Machine Learning Pipeline

**Training process**:
1. Generate synthetic dataset (1000 samples) with controlled random seed
2. Apply eligibility rules to create labeled training data
3. Train Random Forest classifier (100 estimators, max depth 10)
4. Serialize model to disk

**Prediction process**:
1. Load model from disk (or train if not exists)
2. Accept user input for 8 health metrics
3. Transform input to model feature format
4. Generate eligibility prediction
5. Analyze individual factor contributions

## External Dependencies

### Python Libraries

**Streamlit** (Web Framework)
- Purpose: Interactive web application interface
- Used for: UI components, layout, styling, user input handling
- Version: Not specified (latest)

**Plotly** (Visualization)
- Purpose: Interactive data visualization
- Used for: Graph objects (likely for visual factor analysis)
- Version: Not specified (latest)

**Scikit-learn** (Machine Learning)
- Purpose: Machine learning algorithms and utilities
- Components used:
  - `RandomForestClassifier`: Eligibility prediction model
  - Training/prediction pipeline
- Version: Not specified (latest)

**NumPy** (Numerical Computing)
- Purpose: Numerical operations and array handling
- Used for: Data generation, array manipulation, random number generation
- Version: Not specified (latest)

**Pickle** (Serialization)
- Purpose: Model persistence
- Used for: Saving/loading trained ML models
- Note: Standard library module

### Development Environment

**Replit/Nix**
- Platform: Replit cloud development environment
- Configuration: Nix-based workspace (`main.py` placeholder suggests Replit project)

### External Services

No external APIs or third-party services are currently integrated. The application runs entirely self-contained with local model training and prediction.