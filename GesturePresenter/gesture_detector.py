from collections import deque
from config import (
    WRIST,
    INDEX_TIP, INDEX_PIP,
    MIDDLE_TIP, MIDDLE_PIP,
    RING_TIP, RING_PIP,
    PINKY_TIP, PINKY_PIP,
    THUMB_TIP, INDEX_MCP,
    SWIPE_HISTORY_FRAMES,
    SWIPE_VELOCITY_THRESHOLD,
    GESTURE_COOLDOWN_FRAMES,
    PINCH_DISTANCE_THRESHOLD,
)


class GestureDetector:
    def __init__(self):
        self._pos_history = deque(maxlen=SWIPE_HISTORY_FRAMES)
        self._cooldown    = 0

    def detect_swipe(self, landmarks):
        if self._cooldown > 0:
            self._cooldown -= 1

        wrist_x = landmarks[WRIST][0]
        self._pos_history.append(wrist_x)

        if len(self._pos_history) < SWIPE_HISTORY_FRAMES:
            return None

        if self._cooldown > 0:
            return None

        displacement = self._pos_history[-1] - self._pos_history[0]

        if displacement > SWIPE_VELOCITY_THRESHOLD:
            self._cooldown = GESTURE_COOLDOWN_FRAMES
            self._pos_history.clear()
            return 'swipe_right'

        if displacement < -SWIPE_VELOCITY_THRESHOLD:
            self._cooldown = GESTURE_COOLDOWN_FRAMES
            self._pos_history.clear()
            return 'swipe_left'

        return None

    def fingers_up(self, landmarks):
        tips = [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
        pips = [INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]
        return [landmarks[tip][1] < landmarks[pip][1]
                for tip, pip in zip(tips, pips)]

    def is_pointing(self, landmarks):
        up = self.fingers_up(landmarks)
        return up[0] and not up[1] and not up[2] and not up[3]

    def is_pinching(self, landmarks):
        tx, ty   = landmarks[THUMB_TIP][0], landmarks[THUMB_TIP][1]
        ix, iy   = landmarks[INDEX_TIP][0], landmarks[INDEX_TIP][1]
        distance = ((tx - ix) ** 2 + (ty - iy) ** 2) ** 0.5
        return distance < PINCH_DISTANCE_THRESHOLD

    def is_fist(self, landmarks):
        up = self.fingers_up(landmarks)
        return not any(up)

    def is_peace(self, landmarks):
        up = self.fingers_up(landmarks)
        return up[0] and up[1] and not up[2] and not up[3]

    def is_pinky_only(self, landmarks):
        up = self.fingers_up(landmarks)
        return up[3] and not up[0] and not up[1] and not up[2]

    def reset(self):
        self._pos_history.clear()
        self._cooldown = 0
