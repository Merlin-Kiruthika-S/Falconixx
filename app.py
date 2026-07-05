from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import os
import hashlib
import secrets
from datetime import datetime, date

from utils.database import init_db, get_db_connection
from utils.ai_mentor import get_ai_response
from utils.scheduler import generate_study_schedule
from utils.analytics import compute_focus_score, get_performance_data, get_weak_subjects

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

with app.app_context():
    init_db()


def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    data     = request.get_json()
    name     = data.get('name', '').strip()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')
    college  = data.get('college', '').strip()
    semester = data.get('semester', 1)
    if not all([name, email, password]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    pw_hash = hashlib.sha256(password.encode()).hexdigest()
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO users (name, email, password_hash, college, semester) VALUES (?, ?, ?, ?, ?)',
            (name, email, pw_hash, college, semester)
        )
        conn.commit()
        return jsonify({'success': True, 'message': 'Account created successfully'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Email already registered'}), 409
    finally:
        conn.close()


@app.route('/login', methods=['POST'])
def login():
    data     = request.get_json()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')
    pw_hash  = hashlib.sha256(password.encode()).hexdigest()
    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM users WHERE email = ? AND password_hash = ?', (email, pw_hash)
    ).fetchone()
    conn.close()
    if user:
        session['user_id']   = user['id']
        session['user_name'] = user['name']
        return jsonify({'success': True, 'redirect': '/dashboard'})
    return jsonify({'success': False, 'message': 'Invalid email or password'}), 401


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user_name=session.get('user_name'))


@app.route('/schedule')
@login_required
def schedule_page():
    return render_template('schedule.html', user_name=session.get('user_name'))


@app.route('/calendar')
@login_required
def calendar_page():
    return render_template('calendar.html', user_name=session.get('user_name'))


@app.route('/mentor')
@login_required
def mentor_page():
    return render_template('mentor.html', user_name=session.get('user_name'))


@app.route('/analytics')
@login_required
def analytics_page():
    return render_template('analytics.html', user_name=session.get('user_name'))


@app.route('/api/subjects', methods=['GET'])
@login_required
def get_subjects():
    conn = get_db_connection()
    subjects = conn.execute(
        'SELECT * FROM subjects WHERE user_id = ? ORDER BY name',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return jsonify([dict(s) for s in subjects])


@app.route('/api/subjects', methods=['POST'])
@login_required
def add_subject():
    data        = request.get_json()
    name        = data.get('name', '').strip()
    marks       = float(data.get('marks', 0))
    total_marks = float(data.get('total_marks', 100))
    credits     = int(data.get('credits', 3))
    if not name:
        return jsonify({'success': False, 'message': 'Subject name required'}), 400
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO subjects (user_id, name, marks, total_marks, credits) VALUES (?, ?, ?, ?, ?)',
        (session['user_id'], name, marks, total_marks, credits)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'message': 'Subject added'})


@app.route('/api/subjects/<int:subject_id>', methods=['PUT'])
@login_required
def update_subject(subject_id):
    data        = request.get_json()
    marks       = float(data.get('marks', 0))
    total_marks = float(data.get('total_marks', 100))
    conn = get_db_connection()
    conn.execute(
        'UPDATE subjects SET marks = ?, total_marks = ? WHERE id = ? AND user_id = ?',
        (marks, total_marks, subject_id, session['user_id'])
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/subjects/<int:subject_id>', methods=['DELETE'])
@login_required
def delete_subject(subject_id):
    conn = get_db_connection()
    conn.execute(
        'DELETE FROM subjects WHERE id = ? AND user_id = ?',
        (subject_id, session['user_id'])
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/schedule/generate', methods=['POST'])
@login_required
def generate_schedule():
    data            = request.get_json()
    available_hours = float(data.get('available_hours', 4))
    days_ahead      = int(data.get('days_ahead', 7))
    conn     = get_db_connection()
    subjects = conn.execute(
        'SELECT * FROM subjects WHERE user_id = ?', (session['user_id'],)
    ).fetchall()
    conn.close()
    if not subjects:
        return jsonify({'success': False, 'message': 'Add subjects first'}), 400
    schedule = generate_study_schedule(
        [dict(s) for s in subjects], available_hours, days_ahead
    )
    return jsonify({'success': True, 'schedule': schedule})


@app.route('/api/schedule/save', methods=['POST'])
@login_required
def save_schedule():
    data     = request.get_json()
    schedule = data.get('schedule', [])
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM study_sessions WHERE user_id = ? AND status = 'planned'",
        (session['user_id'],)
    )
    for item in schedule:
        conn.execute(
            'INSERT INTO study_sessions (user_id, subject_name, scheduled_date, duration_minutes, status) VALUES (?, ?, ?, ?, ?)',
            (session['user_id'], item['subject'], item['date'], item['duration'], 'planned')
        )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/sessions', methods=['GET'])
@login_required
def get_sessions():
    conn = get_db_connection()
    sessions = conn.execute(
        'SELECT * FROM study_sessions WHERE user_id = ? ORDER BY scheduled_date',
        (session['user_id'],)
    ).fetchall()
    conn.close()
    return jsonify([dict(s) for s in sessions])


@app.route('/api/sessions/<int:session_id>/complete', methods=['POST'])
@login_required
def complete_session(session_id):
    data           = request.get_json()
    actual_minutes = int(data.get('actual_minutes', 0))
    conn = get_db_connection()
    conn.execute(
        "UPDATE study_sessions SET status = 'completed', actual_duration_minutes = ? WHERE id = ? AND user_id = ?",
        (actual_minutes, session_id, session['user_id'])
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/sessions/log', methods=['POST'])
@login_required
def log_session():
    data         = request.get_json()
    subject_name = data.get('subject', '')
    duration     = int(data.get('duration', 0))
    study_date   = data.get('date', str(date.today()))
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO study_sessions (user_id, subject_name, scheduled_date, duration_minutes, actual_duration_minutes, status) VALUES (?, ?, ?, ?, ?, 'completed')",
        (session['user_id'], subject_name, study_date, duration, duration)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/api/analytics', methods=['GET'])
@login_required
def get_analytics():
    conn     = get_db_connection()
    subjects = conn.execute(
        'SELECT * FROM subjects WHERE user_id = ?', (session['user_id'],)
    ).fetchall()
    sessions = conn.execute(
        'SELECT * FROM study_sessions WHERE user_id = ?', (session['user_id'],)
    ).fetchall()
    conn.close()
    subjects_list = [dict(s) for s in subjects]
    sessions_list = [dict(s) for s in sessions]
    focus_score   = compute_focus_score(sessions_list)
    performance   = get_performance_data(subjects_list)
    weak_subjects = get_weak_subjects(subjects_list)
    return jsonify({
        'focus_score'      : focus_score,
        'performance'      : performance,
        'weak_subjects'    : weak_subjects,
        'total_study_hours': sum(
            s.get('actual_duration_minutes', 0) or 0 for s in sessions_list
        ) / 60
    })


@app.route('/api/mentor/chat', methods=['POST'])
@login_required
def mentor_chat():
    data    = request.get_json()
    message = data.get('message', '').strip()
    history = data.get('history', [])
    if not message:
        return jsonify({'success': False, 'message': 'Empty message'}), 400

    conn = get_db_connection()
    subjects = conn.execute(
        'SELECT name, marks, total_marks FROM subjects WHERE user_id = ?',
        (session['user_id'],)
    ).fetchall()
    sessions = conn.execute(
        'SELECT actual_duration_minutes, status FROM study_sessions WHERE user_id = ?',
        (session['user_id'],)
    ).fetchall()
    conn.close()

    total_hours = sum(
        (s['actual_duration_minutes'] or 0)
        for s in sessions if s['status'] == 'completed'
    ) / 60

    planned     = len([s for s in sessions if s['status'] in ('planned', 'completed')])
    completed   = len([s for s in sessions if s['status'] == 'completed'])
    focus_score = round((completed / planned * 100)) if planned else 0

    student_context = {
        'name'             : session.get('user_name', 'Student'),
        'subjects'         : [dict(s) for s in subjects],
        'total_study_hours': round(total_hours, 1),
        'focus_score'      : focus_score,
    }

    response = get_ai_response(message, history, student_context)
    return jsonify({'success': True, 'response': response})


@app.route('/api/profile', methods=['GET'])
@login_required
def get_profile():
    conn = get_db_connection()
    user = conn.execute(
        'SELECT id, name, email, college, semester FROM users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()
    conn.close()
    return jsonify(dict(user))


@app.route('/api/profile', methods=['PUT'])
@login_required
def update_profile():
    data     = request.get_json()
    name     = data.get('name', '').strip()
    college  = data.get('college', '').strip()
    semester = int(data.get('semester', 1))
    conn = get_db_connection()
    conn.execute(
        'UPDATE users SET name = ?, college = ?, semester = ? WHERE id = ?',
        (name, college, semester, session['user_id'])
    )
    conn.commit()
    conn.close()
    session['user_name'] = name
    return jsonify({'success': True})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)