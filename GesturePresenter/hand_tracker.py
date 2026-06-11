import time
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

from config import (
    MAX_NUM_HANDS,
    MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE,
    MODEL_PATH,
)

HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (0,9),(9,10),(10,11),(11,12),
    (0,13),(13,14),(14,15),(15,16),
    (0,17),(17,18),(18,19),(19,20),
    (5,9),(9,13),(13,17),(0,17),
]


class HandTracker:
    def __init__(self):
        base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=MAX_NUM_HANDS,
            min_hand_detection_confidence=MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
        )
        self._detector   = mp_vision.HandLandmarker.create_from_options(options)
        self._start_time = time.time()
        self._hand_count = 0

    @property
    def hand_count(self):
        return self._hand_count

    def process(self, frame):
        h, w = frame.shape[:2]

        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        timestamp_ms = int((time.time() - self._start_time) * 1000)
        result       = self._detector.detect_for_video(mp_image, timestamp_ms)

        annotated = frame.copy()

        self._hand_count = len(result.hand_landmarks) if result.hand_landmarks else 0

        if not result.hand_landmarks:
            return None, None, annotated

        hand_lms        = result.hand_landmarks[0]
        landmarks       = [(lm.x, lm.y, lm.z) for lm in hand_lms]
        pixel_landmarks = [(int(x * w), int(y * h)) for x, y, _ in landmarks]

        for start_idx, end_idx in HAND_CONNECTIONS:
            cv2.line(annotated, pixel_landmarks[start_idx],
                     pixel_landmarks[end_idx], (0, 200, 0), 2)
        for px, py in pixel_landmarks:
            cv2.circle(annotated, (px, py), 5, (0, 0, 255), -1)

        return landmarks, pixel_landmarks, annotated

    def close(self):
        self._detector.close()
