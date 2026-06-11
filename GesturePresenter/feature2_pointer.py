"""
feature2_pointer.py — Laser pointer mode.

Point with your index finger (other fingers curled) →
  a red dot appears on screen and follows your fingertip.

How coordinate mapping works:
  MediaPipe gives normalized coords: x and y in [0.0, 1.0]
  where (0,0) is the top-left of the camera frame.
  We multiply by the screen resolution to get pixel positions:
    screen_x = norm_x * SCREEN_WIDTH
    screen_y = norm_y * SCREEN_HEIGHT
  The frame is already flipped horizontally so left/right feel natural.

Press Q to quit.
"""

import sys
import cv2
import pyautogui

from hand_tracker      import HandTracker
from gesture_detector  import GestureDetector
from smoother          import EMAFilter
from overlay           import OverlayWindow, get_app
from config            import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, INDEX_TIP

# Get the actual screen resolution — this is what we map fingertip coords onto
SCREEN_W, SCREEN_H = pyautogui.size()


def draw_debug(frame, mode, fingers):
    lines = [
        f"Mode   : {mode}",
        f"Fingers: {fingers}",
        "Point (index only) = laser on",
        "Any other pose     = laser off",
        "Press Q to quit",
    ]
    for i, line in enumerate(lines):
        color = (0, 255, 0) if i < 2 else (160, 160, 160)
        cv2.putText(frame, line, (10, 30 + i * 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2, cv2.LINE_AA)


def main():
    app = get_app()

    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
    if not cap.isOpened():
        print(f"ERROR: Cannot open camera {CAMERA_INDEX}")
        sys.exit(1)

    tracker  = HandTracker()
    detector = GestureDetector()

    # Two smoothers — one for x, one for y — so the dot doesn't jump around
    smoother_x = EMAFilter()
    smoother_y = EMAFilter()

    overlay = OverlayWindow(SCREEN_W, SCREEN_H)
    overlay.show()

    print("Laser pointer active. Point with index finger. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        landmarks, pixel_lms, annotated = tracker.process(frame)

        mode    = "idle"
        fingers = "—"

        if landmarks is not None:
            up      = detector.fingers_up(landmarks)
            fingers = f"{'I' if up[0] else '_'} {'M' if up[1] else '_'} {'R' if up[2] else '_'} {'P' if up[3] else '_'}"

            if detector.is_pointing(landmarks):
                mode = "POINTING"

                # Raw fingertip position in normalized coords
                raw_x, raw_y = landmarks[INDEX_TIP][0], landmarks[INDEX_TIP][1]

                # Smooth to remove jitter
                sx = smoother_x.update(raw_x)
                sy = smoother_y.update(raw_y)

                # Map normalized [0,1] → screen pixels
                # This is the coordinate mapping: multiply fraction by screen size
                screen_x = int(sx * SCREEN_W)
                screen_y = int(sy * SCREEN_H)

                overlay.set_dot(screen_x, screen_y)
            else:
                smoother_x.reset()
                smoother_y.reset()
                overlay.hide_dot()
        else:
            detector.reset()
            smoother_x.reset()
            smoother_y.reset()
            overlay.hide_dot()

        draw_debug(annotated, mode, fingers)
        cv2.imshow("Feature 2 — Laser Pointer", annotated)

        # processEvents() keeps the Qt overlay window alive and repainting
        # while we're stuck in the OpenCV frame loop
        app.processEvents()

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    overlay.hide()
    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
