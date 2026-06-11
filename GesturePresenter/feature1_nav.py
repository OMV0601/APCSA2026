"""
feature1_nav.py — Slide navigation via hand swipe.

Swipe right → Right Arrow key (next slide)
Swipe left  → Left Arrow key  (previous slide)

IMPORTANT: click on your presentation app FIRST to give it focus,
then Alt+Tab back won't be needed — pyautogui sends keys to whatever
window is currently focused. You can keep this webcam window visible
but make sure your slides app received the last click.

Press Q to quit.
"""

import cv2
import pyautogui

from hand_tracker import HandTracker
from gesture_detector import GestureDetector
from config import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT

# Prevent pyautogui from throwing an exception if the cursor hits a screen corner
pyautogui.FAILSAFE = False


def draw_debug(frame, last_gesture, status):
    lines = [
        f"Mode   : Navigation",
        f"Status : {status}",
        f"Last   : {last_gesture or 'none'}",
        "",
        "Swipe right = next slide",
        "Swipe left  = prev slide",
        "Press Q to quit",
    ]
    for i, line in enumerate(lines):
        color = (0, 255, 0) if i < 3 else (160, 160, 160)
        cv2.putText(frame, line, (10, 30 + i * 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    if not cap.isOpened():
        print(f"ERROR: Cannot open camera {CAMERA_INDEX}")
        return

    tracker  = HandTracker()
    detector = GestureDetector()
    last_gesture = None

    print("Swipe navigation active. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        landmarks, pixel_lms, annotated = tracker.process(frame)

        if landmarks is not None:
            gesture = detector.detect_swipe(landmarks)

            if gesture == 'swipe_right':
                pyautogui.press('right')
                last_gesture = 'SWIPE RIGHT →'
                print("→ Next slide")
            elif gesture == 'swipe_left':
                pyautogui.press('left')
                last_gesture = 'SWIPE LEFT ←'
                print("← Prev slide")
        else:
            detector.reset()

        draw_debug(annotated, last_gesture, status="Hand detected" if landmarks else "No hand")
        cv2.imshow("Feature 1 — Navigation", annotated)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
