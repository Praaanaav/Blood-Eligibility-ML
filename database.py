import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

DATABASE_URL = os.environ.get('DATABASE_URL')

def get_connection():
    """Get a database connection."""
    return psycopg2.connect(DATABASE_URL)

def init_database():
    """Initialize database tables."""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id SERIAL PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            age INTEGER,
            weight FLOAT,
            hemoglobin FLOAT,
            systolic_bp INTEGER,
            diastolic_bp INTEGER,
            pulse INTEGER,
            temperature FLOAT,
            last_donation_months INTEGER,
            is_eligible BOOLEAN,
            confidence FLOAT
        )
    """)
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS training_data (
            id SERIAL PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            age INTEGER,
            weight FLOAT,
            hemoglobin FLOAT,
            systolic_bp INTEGER,
            diastolic_bp INTEGER,
            pulse INTEGER,
            temperature FLOAT,
            last_donation_months INTEGER,
            is_eligible BOOLEAN,
            verified BOOLEAN DEFAULT FALSE
        )
    """)
    
    conn.commit()
    cur.close()
    conn.close()

def save_prediction(age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, confidence):
    """Save a prediction to the database."""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO predictions (age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, confidence)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """, (age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, confidence))
    
    prediction_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    
    return prediction_id

def get_prediction_stats():
    """Get statistics from all predictions."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            COUNT(*) as total_predictions,
            SUM(CASE WHEN is_eligible THEN 1 ELSE 0 END) as eligible_count,
            SUM(CASE WHEN NOT is_eligible THEN 1 ELSE 0 END) as not_eligible_count,
            AVG(age) as avg_age,
            AVG(weight) as avg_weight,
            AVG(hemoglobin) as avg_hemoglobin,
            AVG(confidence) as avg_confidence
        FROM predictions
    """)
    
    stats = cur.fetchone()
    cur.close()
    conn.close()
    
    return stats

def get_daily_stats():
    """Get daily prediction statistics for trends."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            DATE(created_at) as date,
            COUNT(*) as total,
            SUM(CASE WHEN is_eligible THEN 1 ELSE 0 END) as eligible,
            SUM(CASE WHEN NOT is_eligible THEN 1 ELSE 0 END) as not_eligible
        FROM predictions
        GROUP BY DATE(created_at)
        ORDER BY date DESC
        LIMIT 30
    """)
    
    daily_stats = cur.fetchall()
    cur.close()
    conn.close()
    
    return daily_stats

def get_ineligibility_reasons():
    """Analyze common reasons for ineligibility."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute("""
        SELECT 
            SUM(CASE WHEN age < 18 OR age > 65 THEN 1 ELSE 0 END) as age_issues,
            SUM(CASE WHEN weight < 50 THEN 1 ELSE 0 END) as weight_issues,
            SUM(CASE WHEN hemoglobin < 12.5 THEN 1 ELSE 0 END) as hemoglobin_issues,
            SUM(CASE WHEN systolic_bp < 90 OR systolic_bp > 160 THEN 1 ELSE 0 END) as systolic_issues,
            SUM(CASE WHEN diastolic_bp < 60 OR diastolic_bp > 100 THEN 1 ELSE 0 END) as diastolic_issues,
            SUM(CASE WHEN pulse < 60 OR pulse > 100 THEN 1 ELSE 0 END) as pulse_issues,
            SUM(CASE WHEN temperature < 96.5 OR temperature > 99.5 THEN 1 ELSE 0 END) as temp_issues,
            SUM(CASE WHEN last_donation_months < 3 THEN 1 ELSE 0 END) as donation_interval_issues
        FROM predictions
        WHERE NOT is_eligible
    """)
    
    reasons = cur.fetchone()
    cur.close()
    conn.close()
    
    return reasons

def save_training_data(age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, verified=False):
    """Save verified donor data for model retraining."""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        INSERT INTO training_data (age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, verified)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """, (age, weight, hemoglobin, systolic_bp, diastolic_bp, pulse, temperature, last_donation_months, is_eligible, verified))
    
    training_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    
    return training_id

def get_training_data(verified_only=True):
    """Get training data for model retraining."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    if verified_only:
        cur.execute("SELECT * FROM training_data WHERE verified = TRUE")
    else:
        cur.execute("SELECT * FROM training_data")
    
    data = cur.fetchall()
    cur.close()
    conn.close()
    
    return data

def get_training_data_count():
    """Get count of verified training data."""
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT COUNT(*) FROM training_data WHERE verified = TRUE")
    count = cur.fetchone()[0]
    
    cur.close()
    conn.close()
    
    return count
