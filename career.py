"""
Career guidance module for GradePath.

Provides career recommendations based on subject performance,
interests, and academic strengths.
"""


# Career profiles with subject requirements and descriptions
CAREER_PROFILES = {
    'Engineering': {
        'description': 'Design, build, and maintain structures, machines, and systems that solve real-world problems.',
        'icon': 'cog',
        'subjects_importance': {
            'Mathematics': 1.0,
            'Physical Sciences': 0.9,
            'Information Technology': 0.6,
            'Geography': 0.3
        },
        'min_aps': 30,
        'related_courses': ['BEng', 'BSc Engineering', 'Bachelor of Engineering'],
        'salary_range': 'R250,000 - R800,000+',
        'work_settings': ['Offices', 'Construction sites', 'Factories', 'Laboratories'],
        'skills_needed': ['Problem solving', 'Mathematical thinking', 'Technical aptitude', 'Teamwork']
    },
    'Medicine': {
        'description': 'Diagnose and treat illnesses, help people maintain good health, and save lives.',
        'icon': 'heartbeat',
        'subjects_importance': {
            'Life Sciences': 1.0,
            'Physical Sciences': 0.9,
            'Mathematics': 0.8,
            'English': 0.7
        },
        'min_aps': 35,
        'related_courses': ['MBChB', 'Bachelor of Medicine', 'Bachelor of Surgery'],
        'salary_range': 'R400,000 - R1,500,000+',
        'work_settings': ['Hospitals', 'Clinics', 'Research labs', 'Private practice'],
        'skills_needed': ['Scientific thinking', 'Communication', 'Empathy', 'Attention to detail']
    },
    'Information Technology': {
        'description': 'Work with computer systems, software, and digital technology to create solutions.',
        'icon': 'laptop',
        'subjects_importance': {
            'Information Technology': 1.0,
            'Mathematics': 0.9,
            'Computer Applications Technology': 0.7,
            'English': 0.5
        },
        'min_aps': 28,
        'related_courses': ['BSc IT', 'BCS', 'Bachelor of Computer Science'],
        'salary_range': 'R200,000 - R700,000+',
        'work_settings': ['Offices', 'Remote work', 'Tech companies', 'Startups'],
        'skills_needed': ['Logical thinking', 'Problem solving', 'Technical skills', 'Creativity']
    },
    'Computer Science': {
        'description': 'Study computation, algorithms, and develop advanced software systems.',
        'icon': 'code',
        'subjects_importance': {
            'Mathematics': 1.0,
            'Information Technology': 0.9,
            'Physical Sciences': 0.6,
            'English': 0.5
        },
        'min_aps': 30,
        'related_courses': ['BSc Computer Science', 'BCS', 'Bachelor of Computing'],
        'salary_range': 'R250,000 - R900,000+',
        'work_settings': ['Tech companies', 'Research institutions', 'Remote work'],
        'skills_needed': ['Algorithmic thinking', 'Abstract reasoning', 'Mathematical skills']
    },
    'Law': {
        'description': 'Study and apply legal principles to help people and organisations navigate the legal system.',
        'icon': 'gavel',
        'subjects_importance': {
            'English': 1.0,
            'History': 0.6,
            'Geography': 0.5,
            'Afrikaans': 0.4
        },
        'min_aps': 30,
        'related_courses': ['LLB', 'Bachelor of Laws', 'Bachelor of Legal Science'],
        'salary_range': 'R200,000 - R1,000,000+',
        'work_settings': ['Law firms', 'Courts', 'Corporate legal departments', 'Government'],
        'skills_needed': ['Critical thinking', 'Communication', 'Research', 'Attention to detail']
    },
    'Accounting': {
        'description': 'Manage financial records, prepare reports, and help businesses make financial decisions.',
        'icon': 'calculator',
        'subjects_importance': {
            'Accounting': 1.0,
            'Mathematics': 0.9,
            'Business Studies': 0.7,
            'Economics': 0.6
        },
        'min_aps': 28,
        'related_courses': ['BCom Accounting', 'Bachelor of Accounting', 'CA(SA)'],
        'salary_range': 'R200,000 - R700,000+',
        'work_settings': ['Accounting firms', 'Corporate offices', 'Government'],
        'skills_needed': ['Numerical accuracy', 'Attention to detail', 'Analytical thinking']
    },
    'Finance': {
        'description': 'Manage money, investments, and help individuals and businesses plan for the future.',
        'icon': 'chart-line',
        'subjects_importance': {
            'Mathematics': 1.0,
            'Accounting': 0.8,
            'Economics': 0.8,
            'Business Studies': 0.6
        },
        'min_aps': 30,
        'related_courses': ['BCom Finance', 'BSc Finance', 'Bachelor of Business Science'],
        'salary_range': 'R250,000 - R1,000,000+',
        'work_settings': ['Banks', 'Investment firms', 'Corporate finance departments'],
        'skills_needed': ['Analytical thinking', 'Risk assessment', 'Numerical skills']
    },
    'Education': {
        'description': 'Teach and inspire the next generation, shaping minds and building futures.',
        'icon': 'graduation-cap',
        'subjects_importance': {
            'English': 0.9,
            'Mathematics': 0.7,
            'Life Sciences': 0.6,
            'Afrikaans': 0.5
        },
        'min_aps': 25,
        'related_courses': ['BEd', 'Bachelor of Education', 'PGCE'],
        'salary_range': 'R180,000 - R450,000',
        'work_settings': ['Schools', 'Universities', 'Training centres'],
        'skills_needed': ['Communication', 'Patience', 'Subject knowledge', 'Leadership']
    },
    'Psychology': {
        'description': 'Study the human mind and behaviour, help people with mental health and wellbeing.',
        'icon': 'brain',
        'subjects_importance': {
            'Life Sciences': 0.9,
            'English': 0.8,
            'Mathematics': 0.5,
            'Afrikaans': 0.4
        },
        'min_aps': 28,
        'related_courses': ['BA Psychology', 'BSc Psychology', 'Bachelor of Social Science'],
        'salary_range': 'R180,000 - R600,000+',
        'work_settings': ['Clinics', 'Schools', 'Private practice', 'Research'],
        'skills_needed': ['Empathy', 'Communication', 'Analytical thinking', 'Patience']
    },
    'Architecture': {
        'description': 'Design buildings and spaces that are functional, safe, and beautiful.',
        'icon': 'drafting-compass',
        'subjects_importance': {
            'Mathematics': 0.9,
            'Physical Sciences': 0.7,
            'Geography': 0.6,
            'Information Technology': 0.5
        },
        'min_aps': 30,
        'related_courses': ['BArch', 'Bachelor of Architecture', 'BSc Architectural Studies'],
        'salary_range': 'R200,000 - R700,000+',
        'work_settings': ['Architecture firms', 'Construction companies', 'Government'],
        'skills_needed': ['Creativity', 'Spatial thinking', 'Technical drawing', 'Problem solving']
    },
    'Business': {
        'description': 'Start and run businesses, manage organisations, and lead teams to success.',
        'icon': 'briefcase',
        'subjects_importance': {
            'Business Studies': 1.0,
            'Accounting': 0.8,
            'Economics': 0.7,
            'Mathematics': 0.6
        },
        'min_aps': 26,
        'related_courses': ['BCom', 'BBA', 'Bachelor of Business Administration'],
        'salary_range': 'R180,000 - R800,000+',
        'work_settings': ['Corporate offices', 'Startups', 'Government', 'Non-profits'],
        'skills_needed': ['Leadership', 'Communication', 'Strategic thinking', 'Decision making']
    },
    'Design': {
        'description': 'Create visual content, products, and experiences that communicate ideas.',
        'icon': 'palette',
        'subjects_importance': {
            'Information Technology': 0.8,
            'Mathematics': 0.6,
            'Geography': 0.5,
            'English': 0.5
        },
        'min_aps': 24,
        'related_courses': ['BA Design', 'BDes', 'Bachelor of Visual Arts'],
        'salary_range': 'R150,000 - R500,000+',
        'work_settings': ['Design studios', 'Advertising agencies', 'Freelance'],
        'skills_needed': ['Creativity', 'Visual thinking', 'Technical skills', 'Communication']
    },
    'Marketing': {
        'description': 'Promote products and services, understand consumer behaviour, build brands.',
        'icon': 'bullhorn',
        'subjects_importance': {
            'Business Studies': 0.9,
            'Economics': 0.7,
            'English': 0.7,
            'Information Technology': 0.6
        },
        'min_aps': 25,
        'related_courses': ['BCom Marketing', 'BA Marketing', 'Bachelor of Business Science'],
        'salary_range': 'R180,000 - R600,000+',
        'work_settings': ['Marketing agencies', 'Corporate marketing departments', 'Startups'],
        'skills_needed': ['Communication', 'Creativity', 'Analytical thinking', 'Strategic planning']
    },
    'Environmental Science': {
        'description': 'Study and protect the environment, work on sustainability and conservation.',
        'icon': 'leaf',
        'subjects_importance': {
            'Life Sciences': 0.9,
            'Geography': 0.9,
            'Physical Sciences': 0.7,
            'Mathematics': 0.6
        },
        'min_aps': 28,
        'related_courses': ['BSc Environmental Science', 'BEnvSc', 'Bachelor of Nature Conservation'],
        'salary_range': 'R180,000 - R500,000+',
        'work_settings': ['Government agencies', 'NGOs', 'Research institutions', 'Consulting firms'],
        'skills_needed': ['Scientific thinking', 'Research', 'Communication', 'Problem solving']
    },
    'Health Sciences': {
        'description': 'Work in healthcare to help people stay healthy and recover from illness.',
        'icon': 'stethoscope',
        'subjects_importance': {
            'Life Sciences': 1.0,
            'Physical Sciences': 0.8,
            'Mathematics': 0.7,
            'English': 0.6
        },
        'min_aps': 30,
        'related_courses': ['BSc Health Sciences', 'B Nursing', 'B Physiotherapy'],
        'salary_range': 'R180,000 - R600,000+',
        'work_settings': ['Hospitals', 'Clinics', 'Rehabilitation centres', 'Research'],
        'skills_needed': ['Scientific knowledge', 'Empathy', 'Attention to detail', 'Communication']
    },
    'Social Sciences': {
        'description': 'Study society, human behaviour, and social issues to create positive change.',
        'icon': 'users',
        'subjects_importance': {
            'English': 0.9,
            'Geography': 0.7,
            'History': 0.7,
            'Life Sciences': 0.5
        },
        'min_aps': 25,
        'related_courses': ['BA Social Science', 'BSS', 'Bachelor of Social Work'],
        'salary_range': 'R160,000 - R450,000',
        'work_settings': ['NGOs', 'Government', 'Research', 'Community organisations'],
        'skills_needed': ['Communication', 'Empathy', 'Research', 'Critical thinking']
    },
    'Media': {
        'description': 'Create content, tell stories, and communicate through various media platforms.',
        'icon': 'film',
        'subjects_importance': {
            'English': 1.0,
            'Information Technology': 0.7,
            'Afrikaans': 0.5,
            'Geography': 0.4
        },
        'min_aps': 24,
        'related_courses': ['BA Media Studies', 'BJournalism', 'Bachelor of Arts'],
        'salary_range': 'R150,000 - R500,000+',
        'work_settings': ['Media companies', 'TV stations', 'Online platforms', 'Freelance'],
        'skills_needed': ['Communication', 'Creativity', 'Technical skills', 'Storytelling']
    }
}


def calculate_career_match(career_name, subjects_marks):
    """
    Calculate match percentage for a career based on subject marks.
    
    Args:
        career_name (str): Career category
        subjects_marks (dict): {subject: mark}
    
    Returns:
        dict: {
            'career': str,
            'match_percentage': float,
            'reasons': list,
            'improvements': list
        }
    """
    if career_name not in CAREER_PROFILES:
        return {
            'career': career_name,
            'match_percentage': 0,
            'reasons': ['Career profile not found'],
            'improvements': []
        }
    
    profile = CAREER_PROFILES[career_name]
    subjects_importance = profile['subjects_importance']
    
    total_weight = 0
    weighted_score = 0
    reasons = []
    improvements = []
    
    for subject, importance in subjects_importance.items():
        mark = subjects_marks.get(subject, 0)
        total_weight += importance
        
        if mark > 0:
            # Calculate contribution to match
            contribution = (mark / 100) * importance * 100
            weighted_score += contribution
            
            if mark >= 70:
                reasons.append(f"Strong {subject} performance ({mark}%)")
            elif mark >= 50:
                reasons.append(f"Good {subject} performance ({mark}%)")
            elif mark >= 40:
                reasons.append(f"{subject} is developing ({mark}%)")
                improvements.append(f"Improving {subject} from {mark}% to 60%+ would strengthen your profile")
            else:
                improvements.append(f"{subject} needs significant improvement (currently {mark}%)")
        else:
            improvements.append(f"Taking {subject} would improve your match for this career")
    
    # Calculate match percentage
    if total_weight > 0:
        match_percentage = (weighted_score / (total_weight * 100)) * 100
    else:
        match_percentage = 0
    
    # Ensure match is between 0 and 100
    match_percentage = max(0, min(100, match_percentage))
    
    return {
        'career': career_name,
        'match_percentage': round(match_percentage, 1),
        'reasons': reasons[:5],  # Top 5 reasons
        'improvements': improvements[:3]  # Top 3 improvements
    }


def get_all_career_matches(subjects_marks):
    """
    Get match percentages for all careers.
    
    Args:
        subjects_marks (dict): {subject: mark}
    
    Returns:
        list: List of career matches sorted by match percentage
    """
    matches = []
    
    for career_name in CAREER_PROFILES:
        match = calculate_career_match(career_name, subjects_marks)
        matches.append(match)
    
    # Sort by match percentage (highest first)
    matches.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    return matches


def get_top_careers(subjects_marks, top_n=5):
    """
    Get top N career recommendations.
    
    Args:
        subjects_marks (dict): {subject: mark}
        top_n (int): Number of top careers to return
    
    Returns:
        list: Top N career matches
    """
    all_matches = get_all_career_matches(subjects_marks)
    return all_matches[:top_n]


def get_career_details(career_name):
    """
    Get detailed information about a career.
    
    Args:
        career_name (str): Career category
    
    Returns:
        dict: Career details or None if not found
    """
    if career_name in CAREER_PROFILES:
        profile = CAREER_PROFILES[career_name].copy()
        profile['name'] = career_name
        return profile
    return None


def get_careers_by_subject(subject_name):
    """
    Get careers that value a specific subject.
    
    Args:
        subject_name (str): Subject name
    
    Returns:
        list: Careers that value this subject, sorted by importance
    """
    careers = []
    
    for career_name, profile in CAREER_PROFILES.items():
        if subject_name in profile['subjects_importance']:
            importance = profile['subjects_importance'][subject_name]
            careers.append({
                'career': career_name,
                'importance': importance,
                'description': profile['description']
            })
    
    # Sort by importance (highest first)
    careers.sort(key=lambda x: x['importance'], reverse=True)
    
    return careers


def get_career_advice(career_name, subjects_marks):
    """
    Get personalized advice for a specific career.
    
    Args:
        career_name (str): Career category
        subjects_marks (dict): {subject: mark}
    
    Returns:
        dict: Personalized advice
    """
    match = calculate_career_match(career_name, subjects_marks)
    profile = CAREER_PROFILES.get(career_name, {})
    
    advice = {
        'career': career_name,
        'match_percentage': match['match_percentage'],
        'current_strengths': match['reasons'],
        'areas_to_improve': match['improvements'],
        'recommended_subjects': list(profile.get('subjects_importance', {}).keys()),
        'related_courses': profile.get('related_courses', []),
        'skills_needed': profile.get('skills_needed', []),
        'work_settings': profile.get('work_settings', [])
    }
    
    # Generate overall advice
    if match['match_percentage'] >= 70:
        advice['overall_advice'] = f"Great fit! You have strong potential for {career_name}. Keep up the good work!"
    elif match['match_percentage'] >= 50:
        advice['overall_advice'] = f"Good potential for {career_name}. Focus on improving the areas mentioned."
    else:
        advice['overall_advice'] = f"With some improvements, you could become a strong candidate for {career_name}."
    
    return advice


def explain_match(match_percentage):
    """
    Provide human-readable explanation of match percentage.
    
    Args:
        match_percentage (float): Match percentage
    
    Returns:
        str: Explanation
    """
    if match_percentage >= 80:
        return "Excellent match! Your profile aligns very well with this career."
    elif match_percentage >= 60:
        return "Good match. Your academic profile shows potential for this path."
    elif match_percentage >= 40:
        return "Moderate match. With some improvements, you could strengthen your profile."
    elif match_percentage >= 20:
        return " developing match. Focus on key subjects to improve your fit."
    else:
        return "This career may not be the best fit based on your current subjects."
