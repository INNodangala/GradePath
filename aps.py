"""
APS (Admission Point Score) calculation module for GradePath.

This module handles APS calculations based on South African education standards.
The APS scale is configurable to support different institutional requirements.
"""


# Default APS scale - configurable per institution
DEFAULT_APS_SCALE = {
    (80, 100): 7,
    (70, 79): 6,
    (60, 69): 5,
    (50, 59): 4,
    (40, 49): 3,
    (30, 39): 2,
    (0, 29): 1,
}


def calculate_subject_aps(mark, scale=None):
    """
    Calculate APS points for a single subject mark.
    
    Args:
        mark (int): Subject mark (0-100)
        scale (dict, optional): Custom APS scale. Uses default if None.
    
    Returns:
        int: APS points for the mark
    
    Raises:
        ValueError: If mark is outside valid range (0-100)
    """
    if not isinstance(mark, (int, float)):
        raise ValueError(f"Mark must be a number, got {type(mark).__name__}")
    
    if mark < 0 or mark > 100:
        raise ValueError(f"Mark must be between 0 and 100, got {mark}")
    
    if scale is None:
        scale = DEFAULT_APS_SCALE
    
    for (low, high), points in scale.items():
        if low <= mark <= high:
            return points
    
    return 1  # Default minimum


def calculate_aps(subjects_marks, scale=None, best_subjects=6):
    """
    Calculate total APS from subject marks.
    
    By default, uses the best 6 subjects for APS calculation.
    
    Args:
        subjects_marks (dict): Dictionary of {subject_name: mark}
        scale (dict, optional): Custom APS scale. Uses default if None.
        best_subjects (int): Number of best subjects to use (default: 6)
    
    Returns:
        dict: {
            'total_aps': int,
            'subject_aps': dict of {subject: aps_points},
            'subjects_used': list of subjects used in calculation
        }
    
    Raises:
        ValueError: If no subjects provided or invalid marks
    """
    if not subjects_marks:
        raise ValueError("No subjects provided for APS calculation")
    
    # Calculate APS for each subject
    subject_aps = {}
    for subject, mark in subjects_marks.items():
        subject_aps[subject] = calculate_subject_aps(mark, scale)
    
    # Sort by APS (highest first) and take best subjects
    sorted_subjects = sorted(subject_aps.items(), key=lambda x: x[1], reverse=True)
    subjects_used = sorted_subjects[:best_subjects]
    
    total_aps = sum(aps for _, aps in subjects_used)
    
    return {
        'total_aps': total_aps,
        'subject_aps': dict(subjects_used),
        'subjects_used': [subject for subject, _ in subjects_used]
    }


def get_aps_breakdown(subjects_marks, scale=None):
    """
    Get detailed APS breakdown for all subjects.
    
    Args:
        subjects_marks (dict): Dictionary of {subject_name: mark}
        scale (dict, optional): Custom APS scale. Uses default if None.
    
    Returns:
        list: List of dicts with subject, mark, and aps_points
    """
    breakdown = []
    for subject, mark in subjects_marks.items():
        breakdown.append({
            'subject': subject,
            'mark': mark,
            'aps_points': calculate_subject_aps(mark, scale)
        })
    
    # Sort by mark (highest first)
    breakdown.sort(key=lambda x: x['mark'], reverse=True)
    return breakdown


def get_aps_trend(history):
    """
    Calculate APS trend from history records.
    
    Args:
        history (list): List of dicts with 'aps' and 'date' keys
    
    Returns:
        dict: {
            'current': int or None,
            'previous': int or None,
            'highest': int or None,
            'lowest': int or None,
            'improvement': int or None,
            'trend': str ('improving', 'declining', 'stable', or 'insufficient_data')
        }
    """
    if not history:
        return {
            'current': None,
            'previous': None,
            'highest': None,
            'lowest': None,
            'improvement': None,
            'trend': 'insufficient_data'
        }
    
    # Sort by date (newest first)
    sorted_history = sorted(history, key=lambda x: x['date'], reverse=True)
    
    aps_values = [record['aps'] for record in sorted_history]
    
    current = aps_values[0]
    previous = aps_values[1] if len(aps_values) > 1 else None
    highest = max(aps_values)
    lowest = min(aps_values)
    
    # Calculate improvement from first to latest
    if len(aps_values) >= 2:
        improvement = current - aps_values[-1]
    else:
        improvement = None
    
    # Determine trend
    if len(aps_values) < 2:
        trend = 'insufficient_data'
    elif aps_values[0] > aps_values[1]:
        trend = 'improving'
    elif aps_values[0] < aps_values[1]:
        trend = 'declining'
    else:
        trend = 'stable'
    
    return {
        'current': current,
        'previous': previous,
        'highest': highest,
        'lowest': lowest,
        'improvement': improvement,
        'trend': trend
    }


def explain_aps(aps_value):
    """
    Provide a human-readable explanation of an APS score.
    
    Args:
        aps_value (int): Total APS score
    
    Returns:
        str: Explanation of the APS score
    """
    if aps_value is None:
        return "No APS data available yet."
    
    if aps_value >= 42:
        return "Excellent! Your APS is very competitive for most university programs."
    elif aps_value >= 35:
        return "Great work! Your APS qualifies you for many university programs."
    elif aps_value >= 28:
        return "Good progress! Your APS meets requirements for several programs."
    elif aps_value >= 21:
        return "Your APS is developing. Focus on improving key subjects."
    else:
        return "Your APS needs improvement. Let's work on strengthening your weaker subjects."
