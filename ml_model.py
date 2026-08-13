"""
Machine Learning module for GradePath.

Handles course recommendations using scikit-learn.
Uses RandomForestClassifier for predicting suitable courses.
"""

import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pandas as pd


MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODELS_DIR, 'course_models.pkl')
DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'student_data.csv')


# Subject columns expected by the model
SUBJECT_COLUMNS = [
    'Mathematics', 'Physical Sciences', 'Life Sciences',
    'English', 'Afrikaans', 'Geography', 'History',
    'Accounting', 'Business Studies', 'Economics',
    'Information Technology', 'Computer Applications Technology'
]

# Career categories
CAREER_CATEGORIES = [
    'Engineering', 'Medicine', 'Information Technology', 'Computer Science',
    'Law', 'Accounting', 'Finance', 'Education', 'Psychology',
    'Architecture', 'Design', 'Marketing', 'Business', 'Science',
    'Health Sciences', 'Social Sciences', 'Media', 'Environmental Science'
]


def ensure_models_dir():
    """Create models directory if it doesn't exist."""
    os.makedirs(MODELS_DIR, exist_ok=True)


def load_training_data():
    """
    Load training data from CSV file.
    
    Returns:
        pd.DataFrame: Training data or None if file not found
    """
    if not os.path.exists(DATA_PATH):
        print(f"Training data not found at {DATA_PATH}")
        return None
    
    try:
        df = pd.read_csv(DATA_PATH)
        return df
    except Exception as e:
        print(f"Error loading training data: {e}")
        return None


def prepare_features(df):
    """
    Prepare features for model training.
    
    Args:
        df (pd.DataFrame): Raw training data
    
    Returns:
        tuple: (X, y, feature_names, label_encoder)
    """
    # Ensure all subject columns exist
    for col in SUBJECT_COLUMNS:
        if col not in df.columns:
            df[col] = 0
    
    # Select features
    X = df[SUBJECT_COLUMNS].fillna(0).values
    
    # Target variable (career recommendation)
    if 'career_recommendation' in df.columns:
        y = df['career_recommendation'].values
    elif 'recommended_career' in df.columns:
        y = df['recommended_career'].values
    else:
        # Generate synthetic target based on marks
        y = _generate_career_targets(df)
    
    # Encode labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    return X, y_encoded, SUBJECT_COLUMNS, le


def _generate_career_targets(df):
    """Generate career recommendations based on subject marks."""
    targets = []
    
    for _, row in df.iterrows():
        maths = row.get('Mathematics', 0)
        physics = row.get('Physical Sciences', 0)
        biology = row.get('Life Sciences', 0)
        english = row.get('English', 0)
        accounting = row.get('Accounting', 0)
        it = row.get('Information Technology', 0)
        
        # Simple rule-based career assignment
        if maths >= 70 and physics >= 65:
            targets.append('Engineering')
        elif biology >= 70 and chemistry >= 65:
            targets.append('Medicine')
        elif it >= 65 or maths >= 60:
            targets.append('Information Technology')
        elif accounting >= 65:
            targets.append('Accounting')
        elif english >= 60:
            targets.append('Business')
        else:
            targets.append('General')
    
    return np.array(targets)


def train_model(force_retrain=False):
    """
    Train the ML model if not already trained.
    
    Args:
        force_retrain (bool): Force retraining even if model exists
    
    Returns:
        bool: True if model is ready, False otherwise
    """
    ensure_models_dir()
    
    # Check if model exists and we're not forcing retrain
    if os.path.exists(MODEL_PATH) and not force_retrain:
        print("Model already exists. Use force_retrain=True to retrain.")
        return True
    
    # Load training data
    df = load_training_data()
    if df is None:
        print("Cannot train model without training data.")
        return False
    
    # Prepare features
    X, y, feature_names, label_encoder = prepare_features(df)
    
    if len(X) < 10:
        print("Insufficient training data. Need at least 10 samples.")
        return False
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=10,
        min_samples_split=5
    )
    model.fit(X, y)
    
    # Save model and encoder
    model_data = {
        'model': model,
        'label_encoder': label_encoder,
        'feature_names': feature_names
    }
    joblib.dump(model_data, MODEL_PATH)
    
    print(f"Model trained and saved to {MODEL_PATH}")
    print(f"Training samples: {len(X)}")
    print(f"Features: {feature_names}")
    
    return True


def load_model():
    """
    Load the trained model.
    
    Returns:
        dict: Model data or None if not found
    """
    if not os.path.exists(MODEL_PATH):
        print("No trained model found. Training new model...")
        if not train_model():
            return None
    
    try:
        model_data = joblib.load(MODEL_PATH)
        return model_data
    except Exception as e:
        print(f"Error loading model: {e}")
        return None


def predict_career(subjects_marks):
    """
    Predict career recommendation based on subject marks.
    
    Args:
        subjects_marks (dict): {subject: mark}
    
    Returns:
        dict: {
            'career': str,
            'confidence': float,
            'all_predictions': dict of {career: probability}
        }
    """
    model_data = load_model()
    
    if model_data is None:
        # Return default prediction if no model
        return {
            'career': 'General',
            'confidence': 0.5,
            'all_predictions': {'General': 0.5}
        }
    
    model = model_data['model']
    label_encoder = model_data['label_encoder']
    feature_names = model_data['feature_names']
    
    # Prepare input features
    features = []
    for col in feature_names:
        features.append(subjects_marks.get(col, 0))
    
    X = np.array([features])
    
    # Make prediction
    prediction = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]
    
    # Get career name
    career = label_encoder.inverse_transform([prediction])[0]
    
    # Get all predictions
    all_predictions = {}
    for i, prob in enumerate(probabilities):
        career_name = label_encoder.inverse_transform([i])[0]
        all_predictions[career_name] = round(prob * 100, 1)
    
    # Sort by probability
    all_predictions = dict(sorted(all_predictions.items(), key=lambda x: x[1], reverse=True))
    
    return {
        'career': career,
        'confidence': round(probabilities[prediction] * 100, 1),
        'all_predictions': all_predictions
    }


def predict_careers(subjects_marks, top_n=5):
    """
    Get top N career predictions.
    
    Args:
        subjects_marks (dict): {subject: mark}
        top_n (int): Number of top predictions to return
    
    Returns:
        list: List of dicts with 'career' and 'confidence'
    """
    result = predict_career(subjects_marks)
    
    predictions = []
    for career, confidence in list(result['all_predictions'].items())[:top_n]:
        predictions.append({
            'career': career,
            'confidence': confidence
        })
    
    return predictions


def get_career_details(career_name, subjects_marks):
    """
    Get detailed information about a career match.
    
    Args:
        career_name (str): Career category
        subjects_marks (dict): Student's subject marks
    
    Returns:
        dict: Career details with match explanation
    """
    # Career descriptions and recommended subjects
    career_info = {
        'Engineering': {
            'description': 'Design, build, and maintain structures, machines, and systems.',
            'recommended_subjects': ['Mathematics', 'Physical Sciences', 'Information Technology'],
            'key_skills': ['Problem solving', 'Mathematical thinking', 'Technical aptitude'],
            'related_fields': ['Civil Engineering', 'Mechanical Engineering', 'Electrical Engineering', 'Chemical Engineering']
        },
        'Medicine': {
            'description': 'Diagnose and treat illnesses, help people maintain good health.',
            'recommended_subjects': ['Life Sciences', 'Physical Sciences', 'Mathematics'],
            'key_skills': ['Scientific thinking', 'Communication', 'Empathy'],
            'related_fields': ['General Practice', 'Specialist Medicine', 'Surgery', 'Research']
        },
        'Information Technology': {
            'description': 'Work with computer systems, software, and digital technology.',
            'recommended_subjects': ['Mathematics', 'Information Technology', 'Computer Applications Technology'],
            'key_skills': ['Logical thinking', 'Problem solving', 'Technical skills'],
            'related_fields': ['Software Development', 'Network Administration', 'Cybersecurity', 'Data Science']
        },
        'Computer Science': {
            'description': 'Study computation, algorithms, and software development.',
            'recommended_subjects': ['Mathematics', 'Information Technology', 'Physical Sciences'],
            'key_skills': ['Algorithmic thinking', 'Abstract reasoning', 'Mathematical skills'],
            'related_fields': ['Software Engineering', 'AI/ML', 'Data Science', 'Research']
        },
        'Law': {
            'description': 'Study and apply legal principles to help people and organisations.',
            'recommended_subjects': ['English', 'History', 'Geography'],
            'key_skills': ['Critical thinking', 'Communication', 'Research'],
            'related_fields': ['Criminal Law', 'Corporate Law', 'Human Rights Law', 'Constitutional Law']
        },
        'Accounting': {
            'description': 'Manage financial records, taxes, and business finances.',
            'recommended_subjects': ['Accounting', 'Mathematics', 'Business Studies'],
            'key_skills': ['Numerical accuracy', 'Attention to detail', 'Analytical thinking'],
            'related_fields': ['Chartered Accountant', 'Auditor', 'Tax Specialist', 'Financial Manager']
        },
        'Finance': {
            'description': 'Manage money, investments, and financial planning.',
            'recommended_subjects': ['Mathematics', 'Accounting', 'Economics'],
            'key_skills': ['Analytical thinking', 'Risk assessment', 'Numerical skills'],
            'related_fields': ['Investment Banking', 'Financial Planning', 'Risk Management', 'Insurance']
        },
        'Education': {
            'description': 'Teach and inspire the next generation of learners.',
            'recommended_subjects': ['English', 'Mathematics', 'Life Sciences'],
            'key_skills': ['Communication', 'Patience', 'Subject knowledge'],
            'related_fields': ['Teaching', 'Educational Psychology', 'Curriculum Development', 'Training']
        },
        'Architecture': {
            'description': 'Design buildings and spaces that are functional and beautiful.',
            'recommended_subjects': ['Mathematics', 'Physical Sciences', 'Geography'],
            'key_skills': ['Creativity', 'Spatial thinking', 'Technical drawing'],
            'related_fields': ['Building Design', 'Urban Planning', 'Interior Design', 'Landscape Architecture']
        },
        'Business': {
            'description': 'Start and run businesses, manage organisations.',
            'recommended_subjects': ['Business Studies', 'Accounting', 'Economics'],
            'key_skills': ['Leadership', 'Communication', 'Strategic thinking'],
            'related_fields': ['Management', 'Marketing', 'Human Resources', 'Entrepreneurship']
        },
        'Science': {
            'description': 'Conduct research and discover new knowledge about the world.',
            'recommended_subjects': ['Mathematics', 'Physical Sciences', 'Life Sciences'],
            'key_skills': ['Scientific method', 'Research', 'Analytical thinking'],
            'related_fields': ['Physics', 'Chemistry', 'Biology', 'Environmental Science']
        },
        'Health Sciences': {
            'description': 'Work in healthcare to help people stay healthy.',
            'recommended_subjects': ['Life Sciences', 'Physical Sciences', 'Mathematics'],
            'key_skills': ['Scientific knowledge', 'Empathy', 'Attention to detail'],
            'related_fields': ['Nursing', 'Pharmacy', 'Physiotherapy', 'Dentistry']
        }
    }
    
    # Get career info or use default
    info = career_info.get(career_name, {
        'description': 'A career path matching your academic profile.',
        'recommended_subjects': [],
        'key_skills': [],
        'related_fields': []
    })
    
    # Calculate match explanation
    match_explanation = _explain_career_match(career_name, subjects_marks, info)
    
    return {
        'career': career_name,
        'description': info['description'],
        'recommended_subjects': info['recommended_subjects'],
        'key_skills': info['key_skills'],
        'related_fields': info['related_fields'],
        'match_explanation': match_explanation
    }


def _explain_career_match(career_name, subjects_marks, career_info):
    """Generate explanation for career match."""
    explanations = []
    
    for subject in career_info.get('recommended_subjects', []):
        mark = subjects_marks.get(subject, 0)
        if mark >= 70:
            explanations.append(f"Strong {subject} performance ({mark}%)")
        elif mark >= 50:
            explanations.append(f"Good {subject} performance ({mark}%)")
        elif mark > 0:
            explanations.append(f"Improving {subject} ({mark}%)")
    
    if not explanations:
        return "Your subject profile shows potential for this career path."
    
    return "Your strengths in: " + "; ".join(explanations[:3])


def model_status():
    """Get current model status."""
    if os.path.exists(MODEL_PATH):
        model_data = joblib.load(MODEL_PATH)
        return {
            'trained': True,
            'model_path': MODEL_PATH,
            'features': model_data.get('feature_names', []),
            'n_classes': len(model_data.get('label_encoder', {}).classes_)
        }
    return {
        'trained': False,
        'model_path': MODEL_PATH,
        'features': SUBJECT_COLUMNS,
        'n_classes': 0
    }
