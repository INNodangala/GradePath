"""
Eligibility engine for GradePath.

Rules-based system that checks if students meet university course requirements.
This is separate from ML predictions and course matching scores.
"""

from database import get_course_by_id, get_course_requirements
from aps import calculate_aps


def check_eligibility(user_aps, subjects_marks, course_id):
    """
    Check if a student is eligible for a course.
    
    Args:
        user_aps (int): Student's current APS
        subjects_marks (dict): {subject: mark}
        course_id (int): Course ID to check against
    
    Returns:
        dict: {
            'status': str ('eligible', 'almost_eligible', 'not_eligible', 'insufficient_info'),
            'aps_met': bool,
            'aps_difference': int,
            'subject_requirements': list,
            'missing_requirements': list,
            'near_misses': list,
            'message': str
        }
    """
    course = get_course_by_id(course_id)
    if not course:
        return {
            'status': 'insufficient_info',
            'aps_met': False,
            'aps_difference': 0,
            'subject_requirements': [],
            'missing_requirements': [],
            'near_misses': [],
            'message': 'Course information not found.'
        }
    
    requirements = get_course_requirements(course_id)
    
    # Check APS
    min_aps = course['minimum_aps'] or 0
    aps_met = user_aps >= min_aps
    aps_difference = user_aps - min_aps
    
    # Check subject requirements
    subject_requirements = []
    missing_requirements = []
    near_misses = []
    
    for req in requirements:
        subject = req['subject']
        min_mark = req['minimum_mark'] or 0
        is_required = req['is_required']
        
        student_mark = subjects_marks.get(subject, 0)
        
        req_info = {
            'subject': subject,
            'minimum_mark': min_mark,
            'student_mark': student_mark,
            'met': student_mark >= min_mark,
            'is_required': is_required,
            'notes': req.get('notes', '')
        }
        
        subject_requirements.append(req_info)
        
        if student_mark < min_mark:
            if student_mark >= min_mark - 10:
                # Near miss - within 10% of requirement
                near_misses.append(req_info)
            else:
                missing_requirements.append(req_info)
    
    # Determine status
    status = _determine_status(aps_met, aps_difference, subject_requirements, missing_requirements, near_misses)
    
    # Generate message
    message = _generate_message(status, course, aps_met, aps_difference, missing_requirements, near_misses)
    
    return {
        'status': status,
        'aps_met': aps_met,
        'aps_difference': aps_difference,
        'min_aps': min_aps,
        'subject_requirements': subject_requirements,
        'missing_requirements': missing_requirements,
        'near_misses': near_misses,
        'message': message
    }


def _determine_status(aps_met, aps_difference, subject_requirements, missing_requirements, near_misses):
    """Determine eligibility status."""
    # Check if all requirements are met
    all_subjects_met = all(req['met'] for req in subject_requirements if req['is_required'])
    
    if aps_met and all_subjects_met:
        return 'eligible'
    
    # Check if close to eligible
    if not aps_met and aps_difference >= -5 and not missing_requirements:
        return 'almost_eligible'
    
    if near_misses and not missing_requirements:
        return 'almost_eligible'
    
    # Check if we have enough information
    has_any_marks = any(req['student_mark'] > 0 for req in subject_requirements)
    if not has_any_marks:
        return 'insufficient_info'
    
    return 'not_eligible'


def _generate_message(status, course, aps_met, aps_difference, missing_requirements, near_misses):
    """Generate human-readable eligibility message."""
    course_name = course['name']
    university = course.get('university_name', 'the university')
    
    if status == 'eligible':
        return f"Great news! You currently meet the requirements for {course_name} at {university}."
    
    elif status == 'almost_eligible':
        messages = []
        if not aps_met:
            messages.append(f"Your APS is {abs(aps_difference)} points below the minimum requirement")
        
        for req in near_misses:
            diff = req['minimum_mark'] - req['student_mark']
            messages.append(f"Your {req['subject']} mark is {diff}% below the required {req['minimum_mark']}%")
        
        return f"You're close! To qualify for {course_name}: " + "; ".join(messages) + "."
    
    elif status == 'not_eligible':
        messages = []
        if not aps_met:
            messages.append(f"APS needs to increase by {abs(aps_difference)} points")
        
        for req in missing_requirements[:3]:
            diff = req['minimum_mark'] - req['student_mark']
            if req['student_mark'] > 0:
                messages.append(f"{req['subject']} needs {diff}% improvement")
            else:
                messages.append(f"{req['subject']} is required (minimum {req['minimum_mark']}%)")
        
        return f"To qualify for {course_name}, you need to: " + "; ".join(messages) + "."
    
    else:
        return "We need more information about your subject marks to check eligibility."


def calculate_match_score(user_aps, subjects_marks, course_id):
    """
    Calculate a course match score (0-100).
    
    This is different from eligibility - it shows how well a student's
    profile matches the course requirements.
    
    Args:
        user_aps (int): Student's current APS
        subjects_marks (dict): {subject: mark}
        course_id (int): Course ID
    
    Returns:
        dict: {
            'score': float (0-100),
            'explanation': str,
            'factors': list
        }
    """
    course = get_course_by_id(course_id)
    if not course:
        return {'score': 0, 'explanation': 'Course not found.', 'factors': []}
    
    requirements = get_course_requirements(course_id)
    min_aps = course['minimum_aps'] or 0
    
    score = 0
    factors = []
    
    # APS contribution (40% of score)
    if min_aps > 0:
        aps_ratio = min(user_aps / min_aps, 1.5)  # Cap at 150%
        aps_score = aps_ratio * 40
        score += aps_score
        
        if user_aps >= min_aps:
            factors.append(f"APS ({user_aps}) exceeds minimum ({min_aps})")
        else:
            diff = min_aps - user_aps
            factors.append(f"APS is {diff} points below minimum")
    
    # Subject requirements contribution (60% of score)
    if requirements:
        subject_score = 0
        for req in requirements:
            subject = req['subject']
            min_mark = req['minimum_mark'] or 0
            student_mark = subjects_marks.get(subject, 0)
            
            if min_mark > 0:
                mark_ratio = min(student_mark / min_mark, 1.2)  # Cap at 120%
                subject_score += mark_ratio * (60 / len(requirements))
                
                if student_mark >= min_mark:
                    factors.append(f"{subject} ({student_mark}%) meets requirement ({min_mark}%)")
                else:
                    diff = min_mark - student_mark
                    factors.append(f"{subject} is {diff}% below requirement")
        
        score += subject_score
    
    # Ensure score is between 0 and 100
    score = max(0, min(100, score))
    
    # Generate explanation
    explanation = _generate_match_explanation(score, factors)
    
    return {
        'score': round(score, 1),
        'explanation': explanation,
        'factors': factors
    }


def _generate_match_explanation(score, factors):
    """Generate explanation for match score."""
    if score >= 90:
        return "Excellent match! Your profile aligns very well with this course."
    elif score >= 75:
        return "Strong match. You meet most requirements for this course."
    elif score >= 60:
        return "Good match. With some improvements, you could strengthen your profile."
    elif score >= 40:
        return "Moderate match. You'll need to improve in several areas."
    else:
        return "This course requires significant improvement in your current profile."


def get_improvement_suggestions(user_aps, subjects_marks, course_id):
    """
    Get specific suggestions for improving eligibility.
    
    Args:
        user_aps (int): Student's current APS
        subjects_marks (dict): {subject: mark}
        course_id (int): Course ID
    
    Returns:
        list: List of improvement suggestions
    """
    course = get_course_by_id(course_id)
    if not course:
        return []
    
    requirements = get_course_requirements(course_id)
    min_aps = course['minimum_aps'] or 0
    
    suggestions = []
    
    # APS improvement
    if user_aps < min_aps:
        aps_needed = min_aps - user_aps
        suggestions.append({
            'type': 'aps',
            'subject': 'Overall APS',
            'current': user_aps,
            'target': min_aps,
            'improvement_needed': aps_needed,
            'message': f"Increase your APS by {aps_needed} points (currently {user_aps}, need {min_aps})"
        })
    
    # Subject improvements
    for req in requirements:
        subject = req['subject']
        min_mark = req['minimum_mark'] or 0
        student_mark = subjects_marks.get(subject, 0)
        
        if student_mark < min_mark:
            improvement_needed = min_mark - student_mark
            suggestions.append({
                'type': 'subject',
                'subject': subject,
                'current': student_mark,
                'target': min_mark,
                'improvement_needed': improvement_needed,
                'message': f"Improve {subject} from {student_mark}% to at least {min_mark}% (need +{improvement_needed}%)"
            })
    
    # Sort by improvement needed (largest first)
    suggestions.sort(key=lambda x: x['improvement_needed'], reverse=True)
    
    return suggestions


def get_all_eligibility(user_aps, subjects_marks):
    """
    Check eligibility for all courses.
    
    Args:
        user_aps (int): Student's current APS
        subjects_marks (dict): {subject: mark}
    
    Returns:
        list: List of eligibility results for all courses
    """
    from database import get_all_courses
    
    courses = get_all_courses()
    results = []
    
    for course in courses:
        eligibility = check_eligibility(user_aps, subjects_marks, course['id'])
        match_score = calculate_match_score(user_aps, subjects_marks, course['id'])
        
        results.append({
            'course': course,
            'eligibility': eligibility,
            'match_score': match_score
        })
    
    # Sort by match score (highest first)
    results.sort(key=lambda x: x['match_score']['score'], reverse=True)
    
    return results


def get_eligible_courses(user_aps, subjects_marks):
    """Get courses where student is eligible."""
    all_results = get_all_eligibility(user_aps, subjects_marks)
    return [r for r in all_results if r['eligibility']['status'] == 'eligible']


def get_almost_eligible_courses(user_aps, subjects_marks):
    """Get courses where student is almost eligible."""
    all_results = get_all_eligibility(user_aps, subjects_marks)
    return [r for r in all_results if r['eligibility']['status'] == 'almost_eligible']


def format_eligibility_status(status):
    """Format eligibility status for display."""
    status_map = {
        'eligible': {'label': 'Eligible', 'color': 'success', 'icon': 'check-circle'},
        'almost_eligible': {'label': 'Almost Eligible', 'color': 'warning', 'icon': 'exclamation-circle'},
        'not_eligible': {'label': 'Not Currently Eligible', 'color': 'danger', 'icon': 'times-circle'},
        'insufficient_info': {'label': 'Insufficient Information', 'color': 'info', 'icon': 'question-circle'}
    }
    return status_map.get(status, {'label': status, 'color': 'secondary', 'icon': 'question-circle'})
