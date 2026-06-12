import sys
import cv2
import pyautogui

from hand_tracker     import HandTracker
from gesture_detector import GestureDetector
from smoother         import EMAFilter
from overlay          import OverlayWindow, get_app
from config           import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, INDEX_TIP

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

    tracker    = HandTracker()
    detector   = GestureDetector()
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
                mode     = "POINTING"
                sx       = smoother_x.update(landmarks[INDEX_TIP][0])
                sy       = smoother_y.update(landmarks[INDEX_TIP][1])
                overlay.set_dot(int(sx * SCREEN_W), int(sy * SCREEN_H))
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
        cv2.imshow("Feature 2 - Laser Pointer", annotated)
        app.processEvents()

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    overlay.hide()
    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
