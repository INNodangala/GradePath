"""
GradePath - Flask Application

A career and university guidance web app for South African high school learners.
"""

import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from functools import wraps
from datetime import datetime

from database import (
    initialize_database, create_user, authenticate_user, get_user_by_id,
    update_user_profile, save_subject_marks, get_subject_marks,
    save_aps_history, get_aps_history,
    get_all_universities, get_university_by_id, get_university_courses,
    get_all_courses, get_course_by_id, get_course_requirements, search_courses,
    username_exists
)
from aps import calculate_aps, get_aps_trend, explain_aps, get_aps_breakdown
from career import get_all_career_matches, get_top_careers, get_career_details, get_career_advice
from eligibility import (
    check_eligibility, calculate_match_score, get_improvement_suggestions,
    get_all_eligibility, format_eligibility_status
)
from ml_model import predict_careers, train_model, model_status


app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'gradepath-dev-secret-key-change-in-production')


# ==================== Helper Functions ====================

def login_required(f):
    """Decorator to require login for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Get current logged-in user."""
    if 'user_id' in session:
        return get_user_by_id(session['user_id'])
    return None


def calculate_subject_strengths(subjects_marks):
    """Identify strongest and weakest subjects."""
    if not subjects_marks:
        return {'strong': [], 'weak': [], 'improvements': []}
    
    sorted_subjects = sorted(subjects_marks.items(), key=lambda x: x[1], reverse=True)
    
    strong = [(s, m) for s, m in sorted_subjects if m >= 70][:3]
    weak = [(s, m) for s, m in sorted_subjects if m < 50][:3]
    
    improvements = []
    for subject, mark in sorted_subjects:
        if mark < 60:
            target = min(100, mark + 10)
            improvements.append({
                'subject': subject,
                'current': mark,
                'target': target,
                'message': f"Improving {subject} from {mark}% to {target}% could increase your eligibility for several courses"
            })
    
    return {
        'strong': strong,
        'weak': weak,
        'improvements': improvements[:3]
    }


# ==================== Auth Routes ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        grade = request.form.get('grade', 9, type=int)
        
        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        if grade not in [9, 10, 11, 12]:
            errors.append('Grade must be 9, 10, 11, or 12.')
        if username_exists(username):
            errors.append('Username already exists.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html', username=username, grade=grade)
        
        # Create user
        user_id = create_user(username, password, grade)
        if user_id:
            session['user_id'] = user_id
            session['username'] = username
            flash(f'Welcome to GradePath, {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Registration failed. Please try again.', 'danger')
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        user = authenticate_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ==================== Main Routes ====================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    subjects_marks = get_subject_marks(user['id'])
    aps_history = get_aps_history(user['id'])
    
    # Calculate current APS
    aps_data = None
    if subjects_marks:
        try:
            aps_data = calculate_aps(subjects_marks)
        except ValueError:
            pass
    
    # Get APS trend
    aps_trend = get_aps_trend(aps_history)
    
    # Get subject analysis
    subject_analysis = calculate_subject_strengths(subjects_marks)
    
    # Get career matches
    career_matches = get_top_careers(subjects_marks, top_n=5) if subjects_marks else []
    
    # Get course recommendations
    course_matches = []
    if aps_data:
        eligibility_results = get_all_eligibility(aps_data['total_aps'], subjects_marks)
        course_matches = eligibility_results[:5]
    
    # ML predictions
    ml_predictions = []
    if subjects_marks and model_status()['trained']:
        ml_predictions = predict_careers(subjects_marks, top_n=5)
    
    # APS chart data
    aps_chart_data = {
        'labels': [record['date'][:10] for record in reversed(aps_history)],
        'values': [record['aps'] for record in reversed(aps_history)]
    }
    
    # Subject marks chart data
    subject_chart_data = {
        'labels': list(subjects_marks.keys()),
        'values': list(subjects_marks.values())
    }
    
    return render_template('dashboard.html',
                          user=user,
                          subjects_marks=subjects_marks,
                          aps_data=aps_data,
                          aps_trend=aps_trend,
                          aps_history=aps_history,
                          subject_analysis=subject_analysis,
                          career_matches=career_matches,
                          course_matches=course_matches,
                          ml_predictions=ml_predictions,
                          aps_chart_data=json.dumps(aps_chart_data),
                          subject_chart_data=json.dumps(subject_chart_data),
                          explain_aps=explain_aps)


@app.route('/results', methods=['GET', 'POST'])
@login_required
def results():
    user = get_current_user()
    
    if request.method == 'POST':
        # Get subjects and marks from form
        subjects = request.form.getlist('subjects[]')
        marks = request.form.getlist('marks[]')
        
        # Validation
        errors = []
        subjects_marks = {}
        
        if not subjects or not any(subjects):
            errors.append('Please add at least one subject.')
        else:
            for i, (subject, mark) in enumerate(zip(subjects, marks)):
                subject = subject.strip()
                if not subject:
                    continue
                
                try:
                    mark = int(mark)
                    if mark < 0 or mark > 100:
                        errors.append(f'Mark for {subject} must be between 0 and 100.')
                    elif subject in subjects_marks:
                        errors.append(f'Duplicate subject: {subject}')
                    else:
                        subjects_marks[subject] = mark
                except (ValueError, TypeError):
                    errors.append(f'Invalid mark for {subject}.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('results.html', user=user, subjects_marks=subjects_marks)
        
        # Save marks and calculate APS
        save_subject_marks(user['id'], subjects_marks)
        
        aps_data = calculate_aps(subjects_marks)
        save_aps_history(user['id'], aps_data['total_aps'], subjects_marks)
        
        flash(f'Your APS is {aps_data["total_aps"]}. Results saved!', 'success')
        return redirect(url_for('dashboard'))
    
    # GET request - show form with existing marks
    subjects_marks = get_subject_marks(user['id'])
    return render_template('results.html', user=user, subjects_marks=subjects_marks)


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = get_current_user()
    
    if request.method == 'POST':
        grade = request.form.get('grade', user['grade'], type=int)
        career_interest = request.form.get('career_interest', '')
        
        if grade in [9, 10, 11, 12]:
            update_user_profile(user['id'], grade=grade, career_interest=career_interest)
            flash('Profile updated!', 'success')
        else:
            flash('Invalid grade.', 'danger')
        
        return redirect(url_for('profile'))
    
    return render_template('profile.html', user=user)


# ==================== Career Routes ====================

@app.route('/careers')
@login_required
def careers():
    user = get_current_user()
    subjects_marks = get_subject_marks(user['id'])
    
    # Get all career matches
    career_matches = get_all_career_matches(subjects_marks) if subjects_marks else []
    
    return render_template('careers.html',
                          user=user,
                          career_matches=career_matches,
                          subjects_marks=subjects_marks)


@app.route('/careers/<career_name>')
@login_required
def career_detail(career_name):
    user = get_current_user()
    subjects_marks = get_subject_marks(user['id'])
    
    career_info = get_career_details(career_name)
    if not career_info:
        flash('Career not found.', 'danger')
        return redirect(url_for('careers'))
    
    advice = get_career_advice(career_name, subjects_marks) if subjects_marks else None
    
    return render_template('career_detail.html',
                          user=user,
                          career_name=career_name,
                          career_info=career_info,
                          advice=advice,
                          subjects_marks=subjects_marks)


# ==================== University Routes ====================

@app.route('/universities')
@login_required
def universities():
    user = get_current_user()
    unis = get_all_universities()
    
    return render_template('universities.html',
                          user=user,
                          universities=unis)


@app.route('/universities/<int:uni_id>')
@login_required
def university_detail(uni_id):
    user = get_current_user()
    uni = get_university_by_id(uni_id)
    
    if not uni:
        flash('University not found.', 'danger')
        return redirect(url_for('universities'))
    
    courses = get_university_courses(uni_id)
    subjects_marks = get_subject_marks(user['id'])
    
    # Get eligibility for each course
    course_matches = []
    for course in courses:
        course_reqs = get_course_requirements(course['id'])
        match_score = calculate_match_score(
            calculate_aps(subjects_marks)['total_aps'] if subjects_marks else 0,
            subjects_marks,
            course['id']
        )
        course_matches.append({
            'course': course,
            'match_score': match_score
        })
    
    return render_template('university_detail.html',
                          user=user,
                          university=uni,
                          course_matches=course_matches,
                          subjects_marks=subjects_marks)


# ==================== Course Routes ====================

@app.route('/courses')
@login_required
def courses():
    user = get_current_user()
    query = request.args.get('q', '')
    faculty_filter = request.args.get('faculty', '')
    
    if query or faculty_filter:
        all_courses = search_courses(query, {'faculty': faculty_filter} if faculty_filter else None)
    else:
        all_courses = get_all_courses()
    
    subjects_marks = get_subject_marks(user['id'])
    
    # Get match scores
    course_list = []
    for course in all_courses:
        match_score = calculate_match_score(
            calculate_aps(subjects_marks)['total_aps'] if subjects_marks else 0,
            subjects_marks,
            course['id']
        )
        course_list.append({
            'course': course,
            'match_score': match_score
        })
    
    return render_template('courses.html',
                          user=user,
                          courses=course_list,
                          query=query,
                          faculty_filter=faculty_filter)


@app.route('/courses/<int:course_id>')
@login_required
def course_detail(course_id):
    user = get_current_user()
    course = get_course_by_id(course_id)
    
    if not course:
        flash('Course not found.', 'danger')
        return redirect(url_for('courses'))
    
    requirements = get_course_requirements(course_id)
    subjects_marks = get_subject_marks(user['id'])
    
    # Calculate eligibility and match
    aps_data = calculate_aps(subjects_marks) if subjects_marks else None
    user_aps = aps_data['total_aps'] if aps_data else 0
    
    eligibility = check_eligibility(user_aps, subjects_marks, course_id)
    match_score = calculate_match_score(user_aps, subjects_marks, course_id)
    improvements = get_improvement_suggestions(user_aps, subjects_marks, course_id)
    
    return render_template('course_detail.html',
                          user=user,
                          course=course,
                          requirements=requirements,
                          subjects_marks=subjects_marks,
                          user_aps=user_aps,
                          eligibility=eligibility,
                          match_score=match_score,
                          improvements=improvements,
                          format_eligibility_status=format_eligibility_status)


# ==================== API Endpoints ====================

@app.route('/api/aps', methods=['POST'])
@login_required
def api_calculate_aps():
    """API endpoint to calculate APS."""
    data = request.get_json()
    subjects_marks = data.get('subjects_marks', {})
    
    try:
        aps_data = calculate_aps(subjects_marks)
        return jsonify({'success': True, 'aps': aps_data})
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/careers', methods=['POST'])
@login_required
def api_career_matches():
    """API endpoint to get career matches."""
    data = request.get_json()
    subjects_marks = data.get('subjects_marks', {})
    
    matches = get_all_career_matches(subjects_marks)
    return jsonify({'success': True, 'matches': matches})


# ==================== Error Handlers ====================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500


# ==================== Initialize ====================

if __name__ == '__main__':
    # Initialize database
    initialize_database()
    
    # Train ML model if needed
    if not model_status()['trained']:
        print("Training ML model...")
        train_model()
    
    # Run app
    app.run(debug=True, port=5000)
