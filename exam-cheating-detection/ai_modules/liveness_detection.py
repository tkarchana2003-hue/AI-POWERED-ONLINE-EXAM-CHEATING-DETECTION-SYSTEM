import cv2
import numpy as np
from collections import deque
import time

try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False


class LivenessDetectionModule:
    def __init__(self):
        self.landmarker = None
        self.prev_landmarks = None
        self.face_similarity_history = deque(maxlen=15)
        self.blink_history = deque(maxlen=30)
        self.last_blink_state = None
        self.blink_count = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.MIN_BLINK_INTERVAL = 0.5
        self.MAX_STATIC_FRAMES = 10
        self.static_frame_count = 0

        if MEDIAPIPE_AVAILABLE:
            try:
                base_options = python.BaseOptions(model_asset_path=None)
                options = vision.FaceLandmarkerOptions(
                    base_options=base_options,
                    running_mode=vision.RunningMode.IMAGE,
                    num_faces=1,
                    min_face_detection_confidence=0.5
                )
                self.landmarker = vision.FaceLandmarker.create_from_options(options)
            except Exception:
                self.landmarker = None

    def get_ear(self, landmarks, eye_indices, w, h):
        if not landmarks or max(eye_indices) >= len(landmarks):
            return 0.0
        pts = []
        for idx in eye_indices:
            lm = landmarks[idx]
            pts.append((int(lm.x * w), int(lm.y * h)))
        if len(pts) < 6:
            return 0.0
        A = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        B = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        C = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        if C == 0:
            return 0.0
        return (A + B) / (2.0 * C)

    def compute_face_similarity(self, current, prev):
        if current is None or prev is None:
            return 1.0
        try:
            diffs = []
            for c, p in zip(current[:50], prev[:50]):
                dx = c.x - p.x
                dy = c.y - p.y
                diffs.append(np.sqrt(dx**2 + dy**2))
            return float(np.mean(diffs))
        except Exception:
            return 1.0

    def analyze(self, frame):
        results = {'liveness_score': 1.0, 'is_live': True, 'alert': None}
        h, w = frame.shape[:2]

        if not MEDIAPIPE_AVAILABLE or self.landmarker is None or h == 0 or w == 0:
            return results

        self.frame_count += 1

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            mp_results = self.landmarker.detect(mp_image)

            if mp_results.face_landmarks:
                landmarks = mp_results.face_landmarks[0]

                left_eye = [33, 133, 157, 158, 159, 160, 161, 173]
                right_eye = [362, 263, 387, 386, 385, 384, 398, 466]

                left_ear = self.get_ear(landmarks, left_eye, w, h)
                right_ear = self.get_ear(landmarks, right_eye, w, h)
                avg_ear = (left_ear + right_ear) / 2.0

                is_blink = avg_ear < 0.2
                if self.last_blink_state is not None and self.last_blink_state and not is_blink:
                    self.blink_count += 1
                self.last_blink_state = is_blink
                self.blink_history.append(is_blink)

                if self.prev_landmarks is not None:
                    sim = self.compute_face_similarity(landmarks, self.prev_landmarks)
                    self.face_similarity_history.append(sim)
                self.prev_landmarks = landmarks

                elapsed = time.time() - self.start_time

                if elapsed > 5 and self.frame_count > 15:
                    if self.blink_count == 0:
                        results['alert'] = 'NO_BLINK_DETECTED'
                        results['liveness_score'] = 0.3
                        results['is_live'] = False

                    if len(self.face_similarity_history) == self.face_similarity_history.maxlen:
                        avg_motion = np.mean(self.face_similarity_history)
                        if avg_motion < 0.001:
                            self.static_frame_count += 1
                            if self.static_frame_count > self.MAX_STATIC_FRAMES:
                                results['alert'] = 'FACE_TOO_STATIC'
                                results['liveness_score'] = 0.2
                                results['is_live'] = False
                        else:
                            self.static_frame_count = max(0, self.static_frame_count - 1)

        except Exception:
            pass

        return results
