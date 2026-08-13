"""
Database module for GradePath.

Handles all SQLite database operations including user management,
history tracking, and university/course data.
"""

import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash


DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'users.db')


def get_db():
    """Get database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize database schema."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            grade INTEGER DEFAULT 9,
            career_interest TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Subject marks table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subject_marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            mark INTEGER NOT NULL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            CHECK (mark >= 0 AND mark <= 100)
        )
    ''')
    
    # APS history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS aps_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            aps INTEGER NOT NULL,
            subjects_snapshot TEXT,
            marks_snapshot TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Universities table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS universities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            abbreviation TEXT,
            province TEXT,
            website TEXT,
            description TEXT
        )
    ''')
    
    # Courses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            university_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            faculty TEXT,
            minimum_aps INTEGER,
            description TEXT,
            FOREIGN KEY (university_id) REFERENCES universities(id)
        )
    ''')
    
    # Course requirements table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS course_requirements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            minimum_mark INTEGER DEFAULT 0,
            is_required BOOLEAN DEFAULT 0,
            notes TEXT,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    ''')
    
    conn.commit()
    conn.close()


# ==================== User Functions ====================

def create_user(username, password, grade=9):
    """
    Create a new user account.
    
    Args:
        username (str): Username
        password (str): Plain text password (will be hashed)
        grade (int): Grade level (9-12)
    
    Returns:
        int: User ID if successful, None if username exists
    """
    conn = get_db()
    try:
        password_hash = generate_password_hash(password)
        conn.execute(
            'INSERT INTO users (username, password_hash, grade) VALUES (?, ?, ?)',
            (username, password_hash, grade)
        )
        conn.commit()
        user = conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        return user['id'] if user else None
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def authenticate_user(username, password):
    """
    Authenticate a user.
    
    Args:
        username (str): Username
        password (str): Plain text password
    
    Returns:
        dict: User data if authenticated, None otherwise
    """
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None


def get_user_by_id(user_id):
    """Get user by ID."""
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return dict(user) if user else None


def update_user_profile(user_id, grade=None, career_interest=None):
    """Update user profile."""
    conn = get_db()
    updates = []
    params = []
    
    if grade is not None:
        updates.append('grade = ?')
        params.append(grade)
    if career_interest is not None:
        updates.append('career_interest = ?')
        params.append(career_interest)
    
    if updates:
        params.append(user_id)
        conn.execute(f'UPDATE users SET {", ".join(updates)} WHERE id = ?', params)
        conn.commit()
    conn.close()


def username_exists(username):
    """Check if username already exists."""
    conn = get_db()
    result = conn.execute('SELECT COUNT(*) as count FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return result['count'] > 0


# ==================== Subject Marks Functions ====================

def save_subject_marks(user_id, subjects_marks):
    """
    Save subject marks for a user.
    
    Args:
        user_id (int): User ID
        subjects_marks (dict): {subject_name: mark}
    """
    conn = get_db()
    # Clear existing marks for this user
    conn.execute('DELETE FROM subject_marks WHERE user_id = ?', (user_id,))
    
    # Insert new marks
    for subject, mark in subjects_marks.items():
        conn.execute(
            'INSERT INTO subject_marks (user_id, subject, mark) VALUES (?, ?, ?)',
            (user_id, subject, mark)
        )
    conn.commit()
    conn.close()


def get_subject_marks(user_id):
    """
    Get current subject marks for a user.
    
    Returns:
        dict: {subject_name: mark}
    """
    conn = get_db()
    marks = conn.execute(
        'SELECT subject, mark FROM subject_marks WHERE user_id = ?',
        (user_id,)
    ).fetchall()
    conn.close()
    return {row['subject']: row['mark'] for row in marks}


# ==================== APS History Functions ====================

def save_aps_history(user_id, aps, subjects_marks):
    """
    Save APS record to history.
    
    Args:
        user_id (int): User ID
        aps (int): Calculated APS
        subjects_marks (dict): Subjects and marks at time of calculation
    """
    import json
    conn = get_db()
    conn.execute(
        'INSERT INTO aps_history (user_id, aps, subjects_snapshot, marks_snapshot) VALUES (?, ?, ?, ?)',
        (user_id, aps, json.dumps(list(subjects_marks.keys())), json.dumps(list(subjects_marks.values())))
    )
    conn.commit()
    conn.close()


def get_aps_history(user_id):
    """
    Get APS history for a user.
    
    Returns:
        list: List of dicts with 'aps' and 'date'
    """
    conn = get_db()
    history = conn.execute(
        'SELECT aps, recorded_at as date FROM aps_history WHERE user_id = ? ORDER BY recorded_at DESC',
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in history]


# ==================== University Functions ====================

def get_all_universities():
    """Get all universities."""
    conn = get_db()
    unis = conn.execute('SELECT * FROM universities ORDER BY name').fetchall()
    conn.close()
    return [dict(row) for row in unis]


def get_university_by_id(uni_id):
    """Get university by ID."""
    conn = get_db()
    uni = conn.execute('SELECT * FROM universities WHERE id = ?', (uni_id,)).fetchone()
    conn.close()
    return dict(uni) if uni else None


def get_university_courses(uni_id):
    """Get all courses for a university."""
    conn = get_db()
    courses = conn.execute(
        'SELECT * FROM courses WHERE university_id = ? ORDER BY name',
        (uni_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in courses]


# ==================== Course Functions ====================

def get_all_courses():
    """Get all courses with university info."""
    conn = get_db()
    courses = conn.execute('''
        SELECT c.*, u.name as university_name, u.abbreviation as university_abbr
        FROM courses c
        JOIN universities u ON c.university_id = u.id
        ORDER BY u.name, c.name
    ''').fetchall()
    conn.close()
    return [dict(row) for row in courses]


def get_course_by_id(course_id):
    """Get course by ID with university info."""
    conn = get_db()
    course = conn.execute('''
        SELECT c.*, u.name as university_name, u.abbreviation as university_abbr, u.province
        FROM courses c
        JOIN universities u ON c.university_id = u.id
        WHERE c.id = ?
    ''', (course_id,)).fetchone()
    conn.close()
    return dict(course) if course else None


def get_course_requirements(course_id):
    """Get requirements for a course."""
    conn = get_db()
    reqs = conn.execute(
        'SELECT * FROM course_requirements WHERE course_id = ?',
        (course_id,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in reqs]


def search_courses(query, filters=None):
    """
    Search courses by name, university, or faculty.
    
    Args:
        query (str): Search query
        filters (dict): Optional filters (university_id, faculty, min_aps)
    
    Returns:
        list: Matching courses
    """
    conn = get_db()
    
    sql = '''
        SELECT c.*, u.name as university_name, u.abbreviation as university_abbr
        FROM courses c
        JOIN universities u ON c.university_id = u.id
        WHERE (c.name LIKE ? OR u.name LIKE ? OR c.faculty LIKE ?)
    '''
    params = [f'%{query}%', f'%{query}%', f'%{query}%']
    
    if filters:
        if 'university_id' in filters:
            sql += ' AND c.university_id = ?'
            params.append(filters['university_id'])
        if 'faculty' in filters:
            sql += ' AND c.faculty = ?'
            params.append(filters['faculty'])
        if 'min_aps' in filters:
            sql += ' AND c.minimum_aps <= ?'
            params.append(filters['min_aps'])
    
    sql += ' ORDER BY u.name, c.name'
    
    courses = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in courses]


# ==================== Seed Data Functions ====================

def seed_universities():
    """Seed initial university data."""
    universities = [
        ("University of Cape Town", "UCT", "Western Cape", "https://www.uct.ac.za", "Leading research university in Africa"),
        ("University of the Witwatersrand", "Wits", "Gauteng", "https://www.wits.ac.za", "World-class research university in Johannesburg"),
        ("University of KwaZulu-Natal", "UKZN", "KwaZulu-Natal", "https://www.ukzn.ac.za", "Major university serving KZN province"),
        ("Stellenbosch University", "SU", "Western Cape", "https://www.sun.ac.za", "Research-intensive university in Stellenbosch"),
        ("University of Pretoria", "UP", "Gauteng", "https://www.up.ac.za", "Large research university in Pretoria"),
        ("University of Johannesburg", "UJ", "Gauteng", "https://www.uj.ac.za", "Comprehensive university in Johannesburg"),
        ("University of South Africa", "UNISA", "Gauteng", "https://www.unisa.ac.za", "Largest university in Africa by enrollment"),
        ("Rhodes University", "RU", "Eastern Cape", "https://www.ru.ac.za", "Small, research-focused university in Grahamstown"),
        ("Nelson Mandela University", "NMU", "Eastern Cape", "https://www.mandela.ac.za", "Comprehensive university in Port Elizabeth"),
        ("University of the Free State", "UFS", "Free State", "https://www.ufs.ac.za", "Research university in Bloemfontein"),
        ("North-West University", "NWU", "North West", "https://www.nwu.ac.za", "Comprehensive university with multiple campuses"),
        ("Durban University of Technology", "DUT", "KwaZulu-Natal", "https://www.dut.ac.za", "University of technology in Durban"),
        ("Cape Peninsula University of Technology", "CPUT", "Western Cape", "https://www.cput.ac.za", "University of technology in Cape Town"),
        ("Tshwane University of Technology", "TUT", "Gauteng", "https://www.tut.ac.za", "University of technology in Pretoria"),
        ("Mangosuthu University of Technology", "MUT", "KwaZulu-Natal", "https://www.mut.ac.za", "University of technology in Umlazi"),
        ("Walter Sisulu University", "WSU", "Eastern Cape", "https://www.wsu.ac.za", "Comprehensive university in Mthatha"),
        ("University of Limpopo", "UL", "Limpopo", "https://www.ul.ac.za", "University serving Limpopo province"),
        ("University of Venda", "Univen", "Limpopo", "https://www.univen.ac.za", "University in Thohoyandou"),
        ("Sol Plaatje University", "SPU", "Northern Cape", "https://www.spu.ac.za", "Newest university in Kimberley"),
    ]
    
    conn = get_db()
    for name, abbr, province, website, desc in universities:
        try:
            conn.execute(
                'INSERT INTO universities (name, abbreviation, province, website, description) VALUES (?, ?, ?, ?, ?)',
                (name, abbr, province, website, desc)
            )
        except sqlite3.IntegrityError:
            pass
    conn.commit()
    conn.close()


def seed_courses():
    """Seed initial course data for major universities."""
    conn = get_db()
    
    # Sample courses for UCT
    uct_id = conn.execute('SELECT id FROM universities WHERE abbreviation = ?', ('UCT',)).fetchone()
    if uct_id:
        uct_id = uct_id['id']
        courses = [
            ("Bachelor of Science (BSc)", "Science", 36, "Foundation for science and technology careers"),
            ("Bachelor of Engineering (BEng)", "Engineering", 38, "Professional engineering qualification"),
            ("Bachelor of Commerce (BCom)", "Commerce", 34, "Business and economics foundation"),
            ("Bachelor of Arts (BA)", "Humanities", 30, "Liberal arts and social sciences"),
            ("Bachelor of Medicine (MBChB)", "Health Sciences", 42, "Medical doctor qualification"),
            ("Bachelor of Laws (LLB)", "Law", 36, "Legal qualification"),
        ]
        for name, faculty, min_aps, desc in courses:
            conn.execute(
                'INSERT INTO courses (university_id, name, faculty, minimum_aps, description) VALUES (?, ?, ?, ?, ?)',
                (uct_id, name, faculty, min_aps, desc)
            )
    
    # Sample courses for Wits
    wits_id = conn.execute('SELECT id FROM universities WHERE abbreviation = ?', ('Wits',)).fetchone()
    if wits_id:
        wits_id = wits_id['id']
        courses = [
            ("Bachelor of Science (BSc)", "Science", 35, "Foundation for science and technology careers"),
            ("Bachelor of Engineering (BEng)", "Engineering", 37, "Professional engineering qualification"),
            ("Bachelor of Commerce (BCom)", "Commerce", 33, "Business and economics foundation"),
            ("Bachelor of Arts (BA)", "Humanities", 29, "Liberal arts and social sciences"),
            ("Bachelor of Medicine (MBChB)", "Health Sciences", 41, "Medical doctor qualification"),
            ("Bachelor of Laws (LLB)", "Law", 35, "Legal qualification"),
        ]
        for name, faculty, min_aps, desc in courses:
            conn.execute(
                'INSERT INTO courses (university_id, name, faculty, minimum_aps, description) VALUES (?, ?, ?, ?, ?)',
                (wits_id, name, faculty, min_aps, desc)
            )
    
    # Sample courses for UKZN
    ukzn_id = conn.execute('SELECT id FROM universities WHERE abbreviation = ?', ('UKZN',)).fetchone()
    if ukzn_id:
        ukzn_id = ukzn_id['id']
        courses = [
            ("Bachelor of Science (BSc)", "Science", 33, "Foundation for science and technology careers"),
            ("Bachelor of Engineering (BEng)", "Engineering", 35, "Professional engineering qualification"),
            ("Bachelor of Commerce (BCom)", "Commerce", 32, "Business and economics foundation"),
            ("Bachelor of Arts (BA)", "Humanities", 28, "Liberal arts and social sciences"),
            ("Bachelor of Medicine (MBChB)", "Health Sciences", 40, "Medical doctor qualification"),
            ("Bachelor of Laws (LLB)", "Law", 34, "Legal qualification"),
        ]
        for name, faculty, min_aps, desc in courses:
            conn.execute(
                'INSERT INTO courses (university_id, name, faculty, minimum_aps, description) VALUES (?, ?, ?, ?, ?)',
                (ukzn_id, name, faculty, min_aps, desc)
            )
    
    # Add requirements for Engineering courses
    eng_courses = conn.execute('''
        SELECT c.id FROM courses c WHERE c.name LIKE '%Engineering%'
    ''').fetchall()
    
    for course in eng_courses:
        # Engineering requires Maths and Physical Sciences
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'Mathematics', 60, True, 'Maths is essential for engineering')
        )
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'Physical Sciences', 55, True, 'Physical Sciences required')
        )
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'English', 50, True, 'English language proficiency required')
        )
    
    # Add requirements for Medicine courses
    med_courses = conn.execute('''
        SELECT c.id FROM courses c WHERE c.name LIKE '%Medicine%' OR c.name LIKE '%MBChB%'
    ''').fetchall()
    
    for course in med_courses:
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'Mathematics', 60, True, 'Maths required for medical studies')
        )
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'Physical Sciences', 60, True, 'Physical Sciences required')
        )
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'Life Sciences', 60, True, 'Life Sciences/Biology required')
        )
        conn.execute(
            'INSERT INTO course_requirements (course_id, subject, minimum_mark, is_required, notes) VALUES (?, ?, ?, ?, ?)',
            (course['id'], 'English', 55, True, 'English language proficiency required')
        )
    
    conn.commit()
    conn.close()


def initialize_database():
    """Initialize database with schema and seed data."""
    init_db()
    # Check if data already exists
    conn = get_db()
    count = conn.execute('SELECT COUNT(*) as count FROM universities').fetchone()['count']
    conn.close()
    
    if count == 0:
        seed_universities()
        seed_courses()
