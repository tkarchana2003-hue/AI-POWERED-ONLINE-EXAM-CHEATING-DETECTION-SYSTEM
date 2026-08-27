import base64
import cv2
import numpy as np
from datetime import datetime


def decode_frame(frame_data):
    if ',' in frame_data:
        frame_data = frame_data.split(',')[1]
    img_bytes = base64.b64decode(frame_data)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    return frame


def encode_frame_to_base64(frame):
    _, buffer = cv2.imencode('.jpg', frame)
    return base64.b64encode(buffer).decode('utf-8')


def format_timestamp(ts_str):
    try:
        dt = datetime.fromisoformat(ts_str)
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return ts_str


def calculate_exam_remaining(start_time, duration_minutes):
    elapsed = (datetime.now() - start_time).total_seconds()
    remaining = duration_minutes * 60 - elapsed
    return max(0, int(remaining))
