import cv2
import numpy as np

try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False


class FaceDetectionModule:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.detector = None
        if MEDIAPIPE_AVAILABLE:
            try:
                base_options = python.BaseOptions(model_asset_path=None)
                options = vision.FaceDetectorOptions(
                    base_options=base_options,
                    running_mode=vision.RunningMode.IMAGE,
                    min_detection_confidence=0.5
                )
                self.detector = vision.FaceDetector.create_from_options(options)
            except Exception:
                self.detector = None

    def detect_faces_opencv(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))
        return len(faces), faces

    def detect_faces_mediapipe(self, frame):
        if not MEDIAPIPE_AVAILABLE or self.detector is None:
            return 0, []
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results = self.detector.detect(mp_image)
            if results.detections:
                return len(results.detections), results.detections
        except Exception:
            pass
        return 0, []

    def analyze(self, frame):
        results = {'multiple_faces': False, 'face_present': True, 'face_count': 0, 'alert': None}

        count, faces = self.detect_faces_opencv(frame)
        results['face_count'] = count

        if count == 0:
            if MEDIAPIPE_AVAILABLE and self.detector is not None:
                count, _ = self.detect_faces_mediapipe(frame)
                results['face_count'] = count

        if results['face_count'] == 0:
            results['face_present'] = False
            results['alert'] = 'NO_FACE_DETECTED'
        elif results['face_count'] > 1:
            results['multiple_faces'] = True
            results['alert'] = 'MULTIPLE_FACES_DETECTED'

        return results

    def draw_face_boxes(self, frame, faces):
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return frame
