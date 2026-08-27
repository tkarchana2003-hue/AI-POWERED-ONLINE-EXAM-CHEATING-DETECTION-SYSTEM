import cv2
import numpy as np

try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False


class EyeTrackingModule:
    def __init__(self):
        self.landmarker = None
        self.LEFT_EYE_INDICES = [33, 133, 157, 158, 159, 160, 161, 173]
        self.RIGHT_EYE_INDICES = [362, 263, 387, 386, 385, 384, 398, 466]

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

        self.look_away_count = 0
        self.max_look_away = 30

    def get_ear(self, eye_landmarks, w, h):
        points = []
        for lm in eye_landmarks:
            points.append((int(lm.x * w), int(lm.y * h)))
        if len(points) < 6:
            return 0.0
        A = np.linalg.norm(np.array(points[1]) - np.array(points[5]))
        B = np.linalg.norm(np.array(points[2]) - np.array(points[4]))
        C = np.linalg.norm(np.array(points[0]) - np.array(points[3]))
        if C == 0:
            return 0.0
        return (A + B) / (2.0 * C)

    def analyze(self, frame):
        results = {'looking_away': False, 'eye_closed': False, 'alert': None}
        h, w = frame.shape[:2]

        if not MEDIAPIPE_AVAILABLE or self.landmarker is None:
            return results

        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results_mp = self.landmarker.detect(mp_image)

            if results_mp.face_landmarks:
                landmarks = results_mp.face_landmarks[0]

                left_eye_pts = [landmarks[i] for i in self.LEFT_EYE_INDICES if i < len(landmarks)]
                right_eye_pts = [landmarks[i] for i in self.RIGHT_EYE_INDICES if i < len(landmarks)]

                left_ear = self.get_ear(left_eye_pts, w, h)
                right_ear = self.get_ear(right_eye_pts, w, h)
                avg_ear = (left_ear + right_ear) / 2.0

                if avg_ear < 0.2:
                    self.look_away_count += 1
                    results['eye_closed'] = True
                    if self.look_away_count > self.max_look_away:
                        results['alert'] = 'EYES_CLOSED_EXTENDED'
                else:
                    self.look_away_count = max(0, self.look_away_count - 1)

                if len(landmarks) > 1:
                    nose_tip = landmarks[1]
                    nose_x = nose_tip.x
                    if nose_x < 0.3:
                        results['looking_away'] = True
                        results['alert'] = 'LOOKING_AWAY_LEFT'
                    elif nose_x > 0.7:
                        results['looking_away'] = True
                        results['alert'] = 'LOOKING_AWAY_RIGHT'
        except Exception:
            pass

        return results
