import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'exam_system.db')
SECRET_KEY = 'exam-cheating-detection-secret-key-2026'
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')

FACE_CASCADE_PATH = os.path.join(BASE_DIR, 'haarcascade_frontalface_default.xml')

SUSPICIOUS_THRESHOLD = 0.6
ALERT_COOLDOWN_SECONDS = 10
MAX_ABSENCES = 3

EXAM_DURATION_DEFAULT = 60

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
