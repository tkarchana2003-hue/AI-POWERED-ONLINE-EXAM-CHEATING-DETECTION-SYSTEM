import cv2
import numpy as np


class ObjectDetectionModule:
    def __init__(self):
        self.net = None
        self.classes = []
        self.CLASS_NAMES = [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus',
            'train', 'truck', 'boat', 'traffic light', 'fire hydrant',
            'stop sign', 'parking meter', 'bench', 'bird', 'cat', 'dog',
            'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe',
            'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee',
            'skis', 'snowboard', 'sports ball', 'kite', 'baseball bat',
            'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
            'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl',
            'banana', 'apple', 'sandwich', 'orange', 'broccoli', 'carrot',
            'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
            'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop',
            'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven',
            'toaster', 'sink', 'refrigerator', 'book', 'clock', 'vase',
            'scissors', 'teddy bear', 'hair drier', 'toothbrush'
        ]
        self.SUSPICIOUS_ITEMS = ['cell phone', 'book', 'laptop', 'tv', 'remote']
        self._load_model()

    def _load_model(self):
        try:
            self.net = cv2.dnn.readNetFromCaffe(
                self._get_prototxt(),
                self._get_caffemodel()
            )
        except Exception:
            self.net = None

    def _get_prototxt(self):
        return (
            'MobileNetSSD_deploy.prototxt'
        )

    def _get_caffemodel(self):
        return (
            'MobileNetSSD_deploy.caffemodel'
        )

    def analyze(self, frame):
        results = {
            'suspicious_objects': [],
            'phone_detected': False,
            'book_detected': False,
            'extra_person_detected': False,
            'alert': None
        }

        h, w = frame.shape[:2]
        if h == 0 or w == 0:
            return results

        if self.net is not None:
            try:
                blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5)
                self.net.setInput(blob)
                detections = self.net.forward()

                for i in range(detections.shape[2]):
                    confidence = detections[0, 0, i, 2]
                    if confidence > 0.5:
                        idx = int(detections[0, 0, i, 1])
                        if idx < len(self.CLASS_NAMES):
                            class_name = self.CLASS_NAMES[idx]
                            if class_name in self.SUSPICIOUS_ITEMS:
                                results['suspicious_objects'].append(class_name)
                                if class_name == 'cell phone':
                                    results['phone_detected'] = True
                                    results['alert'] = 'MOBILE_PHONE_DETECTED'
                                elif class_name == 'book':
                                    results['book_detected'] = True
                                    results['alert'] = 'BOOK_DETECTED'
            except Exception:
                pass

        return results
