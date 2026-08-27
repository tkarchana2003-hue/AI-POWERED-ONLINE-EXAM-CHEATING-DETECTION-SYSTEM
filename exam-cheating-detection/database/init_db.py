import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database', 'exam_system.db')


def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(exams)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'question_paper_path' not in columns:
        cursor.execute("ALTER TABLE exams ADD COLUMN question_paper_path TEXT")
    if 'cheating_boundary' not in columns:
        cursor.execute("ALTER TABLE exams ADD COLUMN cheating_boundary REAL DEFAULT 1.0")

    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            face_encoded TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS admins (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS exams (
            exam_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject VARCHAR(100) NOT NULL,
            description TEXT,
            duration INTEGER DEFAULT 60,
            created_by INTEGER,
            cheating_boundary REAL DEFAULT 1.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES admins(admin_id)
        );

        CREATE TABLE IF NOT EXISTS exam_students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (exam_id) REFERENCES exams(exam_id),
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            UNIQUE(exam_id, student_id)
        );

        CREATE TABLE IF NOT EXISTS violations (
            violation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            violation_type VARCHAR(50) NOT NULL,
            severity REAL DEFAULT 0.5,
            details TEXT,
            image_path TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (exam_id) REFERENCES exams(exam_id)
        );

        CREATE TABLE IF NOT EXISTS exam_sessions (
            session_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            start_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            end_time DATETIME,
            status VARCHAR(20) DEFAULT 'in_progress',
            cheating_score REAL DEFAULT 0.0,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (exam_id) REFERENCES exams(exam_id)
        );

        CREATE TABLE IF NOT EXISTS exam_questions (
            question_id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            option_a VARCHAR(255),
            option_b VARCHAR(255),
            option_c VARCHAR(255),
            option_d VARCHAR(255),
            correct_option CHAR(1),
            marks INTEGER DEFAULT 1,
            FOREIGN KEY (exam_id) REFERENCES exams(exam_id)
        );

        CREATE TABLE IF NOT EXISTS student_answers (
            answer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            exam_id INTEGER NOT NULL,
            question_id INTEGER NOT NULL,
            selected_option CHAR(1),
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (exam_id) REFERENCES exams(exam_id),
            FOREIGN KEY (question_id) REFERENCES exam_questions(question_id),
            UNIQUE(student_id, exam_id, question_id)
        );
    ''')

    cursor.execute("SELECT COUNT(*) FROM admins")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)",
                       ('admin', 'admin123'))

    conn.commit()
    conn.close()
    print("Database initialized successfully.")


if __name__ == '__main__':
    init_db()
