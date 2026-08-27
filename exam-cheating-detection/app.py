import base64
import json
import os
import time
from datetime import datetime, timedelta
from io import BytesIO
from functools import wraps

import cv2
import numpy as np
from flask import (Flask, jsonify, redirect, render_template, request,
                   session, url_for, send_from_directory)

from database.init_db import init_db, get_db
from ai_modules.face_detection import FaceDetectionModule
from ai_modules.eye_tracking import EyeTrackingModule
from ai_modules.object_detection import ObjectDetectionModule
from ai_modules.audio_monitor import AudioMonitorModule
from ai_modules.cheating_analyzer import CheatingAnalyzer
from utils.helpers import decode_frame, encode_frame_to_base64
from utils.question_parser import parse_question_paper
from ai_modules.liveness_detection import LivenessDetectionModule
import random
import threading

latest_frames = {}
latest_frames_lock = threading.Lock()

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = 'exam-cheating-detection-secret-key-2026'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

face_detector = FaceDetectionModule()
eye_tracker = EyeTrackingModule()
object_detector = ObjectDetectionModule()
audio_monitor = AudioMonitorModule()
cheating_analyzer = CheatingAnalyzer()
liveness_detector = LivenessDetectionModule()

init_db()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        db = get_db()
        student = db.execute(
            'SELECT * FROM students WHERE email = ? AND password = ?',
            (email, password)
        ).fetchone()
        db.close()
        if student:
            session['user_id'] = student['student_id']
            session['user_name'] = student['name']
            session['user_type'] = 'student'
            return redirect(url_for('student_dashboard'))
        return render_template('login.html', error='Invalid credentials', user_type='student')
    return render_template('login.html', user_type='student')


@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        db = get_db()
        try:
            db.execute(
                'INSERT INTO students (name, email, password) VALUES (?, ?, ?)',
                (name, email, password)
            )
            db.commit()
            db.close()
            return redirect(url_for('student_login'))
        except Exception:
            db.close()
            return render_template('login.html', error='Email already exists', user_type='student')
    return render_template('login.html', user_type='student', register=True)


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        db = get_db()
        admin = db.execute(
            'SELECT * FROM admins WHERE username = ? AND password = ?',
            (username, password)
        ).fetchone()
        db.close()
        if admin:
            session['admin_id'] = admin['admin_id']
            session['admin_name'] = admin['username']
            session['user_type'] = 'admin'
            return redirect(url_for('admin_dashboard'))
        return render_template('login.html', error='Invalid credentials', user_type='admin')
    return render_template('login.html', user_type='admin')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/student/dashboard')
@login_required
def student_dashboard():
    db = get_db()
    exams = db.execute('''
        SELECT e.*, es.status as session_status, es.cheating_score
        FROM exams e
        JOIN exam_students est ON e.exam_id = est.exam_id AND est.student_id = ?
        LEFT JOIN exam_sessions es ON e.exam_id = es.exam_id AND es.student_id = ?
        ORDER BY e.created_at DESC
    ''', (session['user_id'], session['user_id'])).fetchall()
    db.close()
    return render_template('student/dashboard.html', exams=exams)


@app.route('/student/exam/<int:exam_id>')
@login_required
def exam_page(exam_id):
    db = get_db()
    exam = db.execute('SELECT * FROM exams WHERE exam_id = ?', (exam_id,)).fetchone()
    questions = list(db.execute('SELECT * FROM exam_questions WHERE exam_id = ?', (exam_id,)).fetchall())
    random.seed(session['user_id'] * exam_id)
    random.shuffle(questions)

    terminated_session = db.execute('''
        SELECT * FROM exam_sessions
        WHERE student_id = ? AND exam_id = ? AND status = 'terminated'
    ''', (session['user_id'], exam_id)).fetchone()

    if terminated_session:
        db.close()
        return redirect(url_for('student_dashboard'))

    active_session = db.execute('''
        SELECT * FROM exam_sessions
        WHERE student_id = ? AND exam_id = ? AND status = 'in_progress'
    ''', (session['user_id'], exam_id)).fetchone()

    if not active_session:
        db.execute('''
            INSERT INTO exam_sessions (student_id, exam_id, start_time)
            VALUES (?, ?, ?)
        ''', (session['user_id'], exam_id, datetime.now().isoformat()))
        db.commit()
        active_session = db.execute('''
            SELECT * FROM exam_sessions
            WHERE student_id = ? AND exam_id = ? AND status = 'in_progress'
        ''', (session['user_id'], exam_id)).fetchone()

    db.close()
    return render_template('student/exam.html', exam=exam, questions=questions, session=active_session)


@app.route('/api/analyze_frame', methods=['POST'])
@login_required
def analyze_frame():
    data = request.get_json()
    frame_data = data.get('frame')
    exam_id = data.get('exam_id')

    if not frame_data:
        return jsonify({'error': 'No frame data'}), 400

    frame = decode_frame(frame_data)
    if frame is None:
        return jsonify({'error': 'Invalid frame'}), 400

    with latest_frames_lock:
        _, buf = cv2.imencode('.jpg', frame)
        latest_frames[session['user_id']] = {
            'frame': base64.b64encode(buf).decode('utf-8'),
            'timestamp': time.time()
        }

    face_result = face_detector.analyze(frame)
    eye_result = eye_tracker.analyze(frame)
    object_result = object_detector.analyze(frame)
    liveness_result = liveness_detector.analyze(frame)

    audio_result = {'voice_detected': False, 'energy_level': 0.0}
    if face_result.get('face_present') and liveness_result.get('alert'):
        face_result['alert'] = liveness_result['alert']

    analysis = cheating_analyzer.analyze_frame(face_result, eye_result, object_result, audio_result)

    terminated = False
    if analysis['alerts']:
        db = get_db()
        for alert in analysis['alerts']:
            db.execute('''
                INSERT INTO violations (student_id, exam_id, violation_type, severity, details)
                VALUES (?, ?, ?, ?, ?)
            ''', (session['user_id'], exam_id, alert['type'], alert['severity'],
                  json.dumps(alert['details'])))
        if analysis['is_suspicious']:
            db.execute('''
                UPDATE exam_sessions
                SET cheating_score = ?
                WHERE student_id = ? AND exam_id = ? AND status = 'in_progress'
            ''', (analysis['cheating_score'], session['user_id'], exam_id))

        exam = db.execute('SELECT cheating_boundary FROM exams WHERE exam_id = ?', (exam_id,)).fetchone()
        if exam and exam['cheating_boundary'] < 1.0 and analysis['cheating_score'] >= exam['cheating_boundary']:
            db.execute('''
                UPDATE exam_sessions
                SET status = 'terminated', end_time = ?, cheating_score = ?
                WHERE student_id = ? AND exam_id = ? AND status = 'in_progress'
            ''', (datetime.now().isoformat(), analysis['cheating_score'], session['user_id'], exam_id))
            terminated = True

        db.commit()
        db.close()

    return jsonify({
        'face_count': face_result.get('face_count', 0),
        'multiple_faces': face_result.get('multiple_faces', False),
        'face_present': face_result.get('face_present', True),
        'looking_away': eye_result.get('looking_away', False),
        'alerts': [a['type'] for a in analysis['alerts']],
        'cheating_score': analysis['cheating_score'],
        'is_suspicious': analysis['is_suspicious'],
        'terminated': terminated
    })


@app.route('/api/submit_answer', methods=['POST'])
@login_required
def submit_answer():
    data = request.get_json()
    db = get_db()
    try:
        terminated = db.execute('''
            SELECT 1 FROM exam_sessions
            WHERE student_id = ? AND exam_id = ? AND status = 'terminated'
        ''', (session['user_id'], data['exam_id'])).fetchone()
        if terminated:
            return jsonify({'error': 'Exam terminated due to cheating policy violation'}), 403

        db.execute('''
            INSERT OR REPLACE INTO student_answers (student_id, exam_id, question_id, selected_option)
            VALUES (?, ?, ?, ?)
        ''', (session['user_id'], data['exam_id'], data['question_id'], data['selected_option']))
        db.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        db.close()


@app.route('/api/submit_exam/<int:exam_id>', methods=['POST'])
@login_required
def submit_exam(exam_id):
    db = get_db()
    terminated = db.execute('''
        SELECT 1 FROM exam_sessions
        WHERE student_id = ? AND exam_id = ? AND status = 'terminated'
    ''', (session['user_id'], exam_id)).fetchone()
    if terminated:
        db.close()
        return jsonify({'success': True, 'redirect': url_for('student_dashboard')})
    db.execute('''
        UPDATE exam_sessions
        SET end_time = ?, status = 'completed'
        WHERE student_id = ? AND exam_id = ? AND status = 'in_progress'
    ''', (datetime.now().isoformat(), session['user_id'], exam_id))
    db.commit()
    db.close()
    return jsonify({'success': True, 'redirect': url_for('student_dashboard')})


@app.route('/student/results')
@login_required
def student_results():
    db = get_db()
    results = db.execute('''
        SELECT e.exam_id, e.subject, es.cheating_score, es.start_time, es.end_time, es.status,
               (SELECT COUNT(*) FROM violations WHERE student_id = ? AND exam_id = e.exam_id) as violations_count
        FROM exam_sessions es
        JOIN exams e ON es.exam_id = e.exam_id
        WHERE es.student_id = ? AND es.status IN ('completed', 'terminated')
        ORDER BY es.end_time DESC
    ''', (session['user_id'], session['user_id'])).fetchall()
    db.close()
    return render_template('student/results.html', results=results)


@app.route('/student/result/<int:exam_id>')
@login_required
def student_result_detail(exam_id):
    db = get_db()
    exam = db.execute('SELECT * FROM exams WHERE exam_id = ?', (exam_id,)).fetchone()
    session_data = db.execute('''
        SELECT * FROM exam_sessions WHERE student_id = ? AND exam_id = ? AND status IN ('completed', 'terminated')
    ''', (session['user_id'], exam_id)).fetchone()

    if not exam or not session_data:
        db.close()
        return redirect(url_for('student_results'))

    questions = db.execute('SELECT * FROM exam_questions WHERE exam_id = ?', (exam_id,)).fetchall()
    answers = db.execute('''
        SELECT q.*, sa.selected_option
        FROM exam_questions q
        LEFT JOIN student_answers sa ON q.question_id = sa.question_id AND sa.student_id = ? AND sa.exam_id = ?
        WHERE q.exam_id = ?
    ''', (session['user_id'], exam_id, exam_id)).fetchall()

    violations = db.execute('''
        SELECT * FROM violations WHERE student_id = ? AND exam_id = ? ORDER BY timestamp ASC
    ''', (session['user_id'], exam_id)).fetchall()

    correct_count = sum(1 for a in answers if a['selected_option'] == a['correct_option'])
    total_questions = len(questions)
    score_pct = round((correct_count / total_questions * 100) if total_questions > 0 else 0, 1)

    db.close()
    return render_template('student/result_detail.html', exam=exam, session=session_data,
                           answers=answers, violations=violations, correct_count=correct_count,
                           total_questions=total_questions, score_pct=score_pct)


@app.route('/admin/result/<int:exam_id>/<int:student_id>')
@admin_required
def admin_result_detail(exam_id, student_id):
    db = get_db()
    exam = db.execute('SELECT * FROM exams WHERE exam_id = ?', (exam_id,)).fetchone()
    student = db.execute('SELECT * FROM students WHERE student_id = ?', (student_id,)).fetchone()
    session_data = db.execute('''
        SELECT * FROM exam_sessions WHERE student_id = ? AND exam_id = ?
    ''', (student_id, exam_id)).fetchone()

    if not exam or not student:
        db.close()
        return redirect(url_for('admin_reports'))

    questions = db.execute('SELECT * FROM exam_questions WHERE exam_id = ?', (exam_id,)).fetchall()
    answers = db.execute('''
        SELECT q.*, sa.selected_option
        FROM exam_questions q
        LEFT JOIN student_answers sa ON q.question_id = sa.question_id AND sa.student_id = ? AND sa.exam_id = ?
        WHERE q.exam_id = ?
    ''', (student_id, exam_id, exam_id)).fetchall()

    violations = db.execute('''
        SELECT * FROM violations WHERE student_id = ? AND exam_id = ? ORDER BY timestamp ASC
    ''', (student_id, exam_id)).fetchall()

    correct_count = sum(1 for a in answers if a['selected_option'] == a['correct_option'])
    total_questions = len(questions)
    score_pct = round((correct_count / total_questions * 100) if total_questions > 0 else 0, 1)

    db.close()
    return render_template('admin/result_detail.html', exam=exam, student=student,
                           session=session_data, answers=answers, violations=violations,
                           correct_count=correct_count, total_questions=total_questions,
                           score_pct=score_pct)


@app.route('/api/violations/<int:exam_id>')
@login_required
def get_violations(exam_id):
    db = get_db()
    violations = db.execute('''
        SELECT * FROM violations
        WHERE student_id = ? AND exam_id = ?
        ORDER BY timestamp DESC
    ''', (session['user_id'], exam_id)).fetchall()
    db.close()
    return jsonify([dict(v) for v in violations])


@app.route('/admin')
@admin_required
def admin_dashboard():
    db = get_db()
    stats = {
        'students': db.execute('SELECT COUNT(*) as c FROM students').fetchone()['c'],
        'exams': db.execute('SELECT COUNT(*) as c FROM exams').fetchone()['c'],
        'violations': db.execute('SELECT COUNT(*) as c FROM violations').fetchone()['c'],
        'active_sessions': db.execute(
            "SELECT COUNT(*) as c FROM exam_sessions WHERE status = 'in_progress'"
        ).fetchone()['c'],
    }
    recent_violations = db.execute('''
        SELECT v.*, s.name as student_name, e.subject as exam_subject
        FROM violations v
        JOIN students s ON v.student_id = s.student_id
        JOIN exams e ON v.exam_id = e.exam_id
        ORDER BY v.timestamp DESC LIMIT 20
    ''').fetchall()

    chart_labels, chart_data = [], []
    for i in range(6, -1, -1):
        from datetime import timedelta
        day = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        count = db.execute(
            "SELECT COUNT(*) as c FROM violations WHERE date(timestamp) = ?", (day,)
        ).fetchone()['c']
        chart_labels.append((datetime.now() - timedelta(days=i)).strftime('%a'))
        chart_data.append(count)

    db.close()
    return render_template('admin/dashboard.html', stats=stats, violations=recent_violations,
                           chart_labels=chart_labels, chart_data=chart_data)


@app.route('/admin/exams')
@admin_required
def admin_exams():
    db = get_db()
    exams = db.execute('''
        SELECT e.*, a.username as created_by_name
        FROM exams e
        JOIN admins a ON e.created_by = a.admin_id
        ORDER BY e.created_at DESC
    ''').fetchall()
    db.close()
    return render_template('admin/exams.html', exams=exams)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/admin/exam/create', methods=['GET', 'POST'])
@admin_required
def create_exam():
    if request.method == 'POST':
        subject = request.form.get('subject')
        description = request.form.get('description')
        duration = request.form.get('duration', 60)
        cheating_boundary = float(request.form.get('cheating_boundary', 1.0))
        student_ids = request.form.getlist('student_ids')
        upload_mode = request.form.get('upload_mode', 'manual')

        db = get_db()
        cursor = db.execute('''
            INSERT INTO exams (subject, description, duration, cheating_boundary, created_by)
            VALUES (?, ?, ?, ?, ?)
        ''', (subject, description, int(duration), cheating_boundary, session['admin_id']))
        exam_id = cursor.lastrowid

        for student_id in student_ids:
            db.execute('''
                INSERT OR IGNORE INTO exam_students (exam_id, student_id)
                VALUES (?, ?)
            ''', (exam_id, int(student_id)))

        question_paper_path = None

        if upload_mode == 'file' and 'question_paper' in request.files:
            file = request.files['question_paper']
            if file and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"exam_{exam_id}_{subject}.{ext}"
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                question_paper_path = filename

                db.execute('UPDATE exams SET question_paper_path = ? WHERE exam_id = ?',
                           (question_paper_path, exam_id))

                questions = parse_question_paper(file_path)
                for q in questions:
                    db.execute('''
                        INSERT INTO exam_questions (exam_id, question_text, option_a, option_b, option_c, option_d, correct_option)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (exam_id, q['question_text'], q['option_a'], q['option_b'],
                          q['option_c'], q['option_d'], q['correct_option']))

        if upload_mode == 'manual':
            questions = request.form.getlist('question_text')
            options_a = request.form.getlist('option_a')
            options_b = request.form.getlist('option_b')
            options_c = request.form.getlist('option_c')
            options_d = request.form.getlist('option_d')
            correct_options = request.form.getlist('correct_option')

            for i in range(len(questions)):
                if questions[i].strip():
                    db.execute('''
                        INSERT INTO exam_questions (exam_id, question_text, option_a, option_b, option_c, option_d, correct_option)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (exam_id, questions[i], options_a[i], options_b[i], options_c[i], options_d[i], correct_options[i]))

        db.commit()
        db.close()
        return redirect(url_for('admin_exams'))

    db = get_db()
    students = db.execute('SELECT student_id, name, email FROM students ORDER BY name').fetchall()
    db.close()
    return render_template('admin/create_exam.html', students=students)


@app.route('/admin/exam/<int:exam_id>/paper')
@admin_required
def view_question_paper(exam_id):
    db = get_db()
    exam = db.execute('SELECT * FROM exams WHERE exam_id = ?', (exam_id,)).fetchone()
    db.close()
    if exam and exam['question_paper_path']:
        return send_from_directory(app.config['UPLOAD_FOLDER'], exam['question_paper_path'])
    return "No question paper uploaded", 404


@app.route('/admin/students')
@admin_required
def admin_students():
    db = get_db()
    students = db.execute('SELECT * FROM students ORDER BY name').fetchall()
    db.close()
    return render_template('admin/students.html', students=students)


@app.route('/admin/live')
@admin_required
def live_monitor():
    db = get_db()
    active_sessions = db.execute('''
        SELECT es.*, s.name as student_name, s.email, e.subject as exam_subject
        FROM exam_sessions es
        JOIN students s ON es.student_id = s.student_id
        JOIN exams e ON es.exam_id = e.exam_id
        WHERE es.status = 'in_progress'
        ORDER BY es.start_time DESC
    ''').fetchall()
    db.close()
    return render_template('admin/live_monitor.html', sessions=active_sessions)


@app.route('/admin/reports')
@admin_required
def admin_reports():
    db = get_db()
    exam_id = request.args.get('exam_id')
    student_id = request.args.get('student_id')

    query = '''
        SELECT v.*, s.name as student_name, e.subject as exam_subject
        FROM violations v
        JOIN students s ON v.student_id = s.student_id
        JOIN exams e ON v.exam_id = e.exam_id
        WHERE 1=1
    '''
    params = []

    if exam_id:
        query += ' AND v.exam_id = ?'
        params.append(int(exam_id))
    if student_id:
        query += ' AND v.student_id = ?'
        params.append(int(student_id))

    query += ' ORDER BY v.timestamp DESC LIMIT 100'

    violations = db.execute(query, params).fetchall()

    exams = db.execute('SELECT * FROM exams ORDER BY subject').fetchall()
    students = db.execute('SELECT * FROM students ORDER BY name').fetchall()

    report_data = {}
    for v in violations:
        key = f"{v['student_name']}_{v['exam_subject']}"
        if key not in report_data:
            report_data[key] = {
                'student_name': v['student_name'],
                'exam_subject': v['exam_subject'],
                'total_violations': 0,
                'violation_types': {},
                'max_severity': 0.0,
                'student_id': v['student_id'],
                'exam_id': v['exam_id']
            }
        report_data[key]['total_violations'] += 1
        report_data[key]['violation_types'][v['violation_type']] = \
            report_data[key]['violation_types'].get(v['violation_type'], 0) + 1
        report_data[key]['max_severity'] = max(report_data[key]['max_severity'], v['severity'])

    db.close()
    return render_template('admin/reports.html', violations=violations,
                           report_data=report_data.values(), exams=exams, students=students)


@app.route('/admin/violations/clear/<int:exam_id>/<int:student_id>', methods=['POST'])
@admin_required
def clear_violations(exam_id, student_id):
    db = get_db()
    db.execute('DELETE FROM violations WHERE exam_id = ? AND student_id = ?',
               (exam_id, student_id))
    db.commit()
    db.close()
    return jsonify({'success': True})


@app.route('/api/live/sessions')
@admin_required
def live_sessions_data():
    db = get_db()
    sessions = db.execute('''
        SELECT es.*, s.name as student_name, s.email, e.subject as exam_subject
        FROM exam_sessions es
        JOIN students s ON es.student_id = s.student_id
        JOIN exams e ON es.exam_id = e.exam_id
        WHERE es.status = 'in_progress'
        ORDER BY es.start_time DESC
    ''').fetchall()

    result = []
    for s in sessions:
        recent_violations = db.execute('''
            SELECT violation_type, severity, timestamp
            FROM violations
            WHERE student_id = ? AND exam_id = ?
            ORDER BY timestamp DESC LIMIT 5
        ''', (s['student_id'], s['exam_id'])).fetchall()

        with latest_frames_lock:
            frame_info = latest_frames.get(s['student_id'])
            frame_b64 = frame_info['frame'] if frame_info else None

        result.append({
            'student_name': s['student_name'],
            'email': s['email'],
            'exam_subject': s['exam_subject'],
            'cheating_score': s['cheating_score'],
            'start_time': s['start_time'],
            'session_id': s['session_id'],
            'student_id': s['student_id'],
            'exam_id': s['exam_id'],
            'violations': [dict(v) for v in recent_violations],
            'frame': frame_b64
        })

    db.close()
    return jsonify(result)


@app.route('/api/violations/stats')
@admin_required
def violations_stats():
    db = get_db()
    rows = db.execute('''
        SELECT violation_type, COUNT(*) as count
        FROM violations
        GROUP BY violation_type
        ORDER BY count DESC
    ''').fetchall()
    db.close()
    return jsonify({
        'labels': [r['violation_type'] for r in rows],
        'values': [r['count'] for r in rows]
    })


@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
