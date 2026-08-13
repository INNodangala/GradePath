"""
Tests for GradePath application.
"""

import os
import sys
import pytest

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aps import calculate_subject_aps, calculate_aps, get_aps_trend, explain_aps
from career import calculate_career_match, get_all_career_matches
from eligibility import check_eligibility, calculate_match_score
from database import create_user, authenticate_user, username_exists


class TestAPSCalculation:
    """Test APS calculation functions."""
    
    def test_mark_80_gives_7_points(self):
        assert calculate_subject_aps(80) == 7
    
    def test_mark_100_gives_7_points(self):
        assert calculate_subject_aps(100) == 7
    
    def test_mark_70_gives_6_points(self):
        assert calculate_subject_aps(70) == 6
    
    def test_mark_79_gives_6_points(self):
        assert calculate_subject_aps(79) == 6
    
    def test_mark_60_gives_5_points(self):
        assert calculate_subject_aps(60) == 5
    
    def test_mark_69_gives_5_points(self):
        assert calculate_subject_aps(69) == 5
    
    def test_mark_50_gives_4_points(self):
        assert calculate_subject_aps(50) == 4
    
    def test_mark_59_gives_4_points(self):
        assert calculate_subject_aps(59) == 4
    
    def test_mark_40_gives_3_points(self):
        assert calculate_subject_aps(40) == 3
    
    def test_mark_49_gives_3_points(self):
        assert calculate_subject_aps(49) == 3
    
    def test_mark_30_gives_2_points(self):
        assert calculate_subject_aps(30) == 2
    
    def test_mark_39_gives_2_points(self):
        assert calculate_subject_aps(39) == 2
    
    def test_mark_0_gives_1_point(self):
        assert calculate_subject_aps(0) == 1
    
    def test_mark_29_gives_1_point(self):
        assert calculate_subject_aps(29) == 1
    
    def test_invalid_mark_raises_error(self):
        with pytest.raises(ValueError):
            calculate_subject_aps(-1)
        with pytest.raises(ValueError):
            calculate_subject_aps(101)
    
    def test_calculate_aps_returns_dict(self):
        result = calculate_aps({'Math': 80, 'English': 70})
        assert 'total_aps' in result
        assert 'subject_aps' in result
        assert 'subjects_used' in result
    
    def test_calculate_aps_uses_best_6(self):
        subjects = {
            'Math': 90, 'English': 80, 'Science': 70,
            'History': 60, 'Geography': 50, 'Art': 40,
            'Music': 30, 'PE': 20
        }
        result = calculate_aps(subjects)
        assert len(result['subjects_used']) == 6
    
    def test_calculate_aps_empty_raises_error(self):
        with pytest.raises(ValueError):
            calculate_aps({})


class TestAPSTrend:
    """Test APS trend calculation."""
    
    def test_empty_history(self):
        result = get_aps_trend([])
        assert result['trend'] == 'insufficient_data'
        assert result['current'] is None
    
    def test_single_entry(self):
        history = [{'aps': 25, 'date': '2024-01-01'}]
        result = get_aps_trend(history)
        assert result['current'] == 25
        assert result['trend'] == 'insufficient_data'
    
    def test_improving_trend(self):
        history = [
            {'aps': 30, 'date': '2024-01-01'},
            {'aps': 25, 'date': '2024-01-02'}
        ]
        result = get_aps_trend(history)
        assert result['trend'] == 'improving'
        assert result['improvement'] == 5
    
    def test_declining_trend(self):
        history = [
            {'aps': 25, 'date': '2024-01-01'},
            {'aps': 30, 'date': '2024-01-02'}
        ]
        result = get_aps_trend(history)
        assert result['trend'] == 'declining'
    
    def test_stable_trend(self):
        history = [
            {'aps': 28, 'date': '2024-01-01'},
            {'aps': 28, 'date': '2024-01-02'}
        ]
        result = get_aps_trend(history)
        assert result['trend'] == 'stable'


class TestCareerMatch:
    """Test career matching functions."""
    
    def test_engineering_match_with_strong_math(self):
        marks = {
            'Mathematics': 85,
            'Physical Sciences': 80,
            'English': 65,
            'Life Sciences': 50
        }
        result = calculate_career_match('Engineering', marks)
        assert result['match_percentage'] > 70
        assert result['career'] == 'Engineering'
    
    def test_medicine_match_with_strong_biology(self):
        marks = {
            'Life Sciences': 85,
            'Physical Sciences': 75,
            'Mathematics': 70,
            'English': 65
        }
        result = calculate_career_match('Medicine', marks)
        assert result['match_percentage'] > 70
    
    def test_all_careers_returned(self):
        marks = {'Mathematics': 70, 'English': 65}
        results = get_all_career_matches(marks)
        assert len(results) > 0
        assert all('career' in r for r in results)
        assert all('match_percentage' in r for r in results)


class TestEligibility:
    """Test eligibility checking functions."""
    
    def test_eligible_status(self):
        # This would need mock database, simplified test
        marks = {'Mathematics': 70, 'Physical Sciences': 65, 'English': 60}
        result = check_eligibility(35, marks, 1)  # course_id 1
        assert 'status' in result
        assert 'aps_met' in result
    
    def test_match_score_returns_dict(self):
        marks = {'Mathematics': 70, 'Physical Sciences': 65}
        result = calculate_match_score(35, marks, 1)
        assert 'score' in result
        assert 'explanation' in result
        assert 0 <= result['score'] <= 100


class TestDatabase:
    """Test database helper functions."""
    
    def test_username_exists(self):
        # This would need a test database
        result = username_exists('testuser12345')
        assert isinstance(result, bool)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
