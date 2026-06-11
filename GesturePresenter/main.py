import sys
import cv2
import pyautogui

from hand_tracker     import HandTracker
from gesture_detector import GestureDetector
from smoother         import EMAFilter
from overlay          import OverlayWindow, get_app
from config           import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    INDEX_TIP, THUMB_TIP
)

SCREEN_W, SCREEN_H = pyautogui.size()
pyautogui.FAILSAFE = False


def draw_debug(frame, mode, last_action, fingers):
    lines = [
        f"Mode        : {mode}",
        f"Last action : {last_action or 'none'}",
        f"Fingers     : {fingers}",
        "",
        "Pinky only   = spotlight laser",
        "Index only   = laser pointer",
        "Pinch        = draw",
        "Fist         = clear drawings",
        "Swipe        = change slide",
        "Q = quit",
    ]
    for i, line in enumerate(lines):
        color = (0, 255, 0) if i < 3 else (255, 200, 120)
        cv2.putText(frame, line, (10, 30 + i * 26),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.58, color, 2, cv2.LINE_AA)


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

    last_action  = None
    was_pointing = False
    was_pinching = False
    fist_fired   = False

    print("Gesture Presenter running. Press Q to quit.")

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

            if detector.is_pinching(landmarks):
                mode         = "DRAWING"
                was_pointing = False
                fist_fired   = False
                overlay.hide_dot()

                tx, ty = landmarks[THUMB_TIP][0], landmarks[THUMB_TIP][1]
                ix, iy = landmarks[INDEX_TIP][0],  landmarks[INDEX_TIP][1]
                sx = smoother_x.update((tx + ix) / 2)
                sy = smoother_y.update((ty + iy) / 2)
                px, py = int(sx * SCREEN_W), int(sy * SCREEN_H)

                if not was_pinching:
                    overlay.start_stroke(px, py)
                else:
                    overlay.extend_stroke(px, py)

                was_pinching = True
                last_action  = "DRAWING"

            elif detector.is_pinky_only(landmarks):
                mode         = "SPOTLIGHT LASER"
                was_pointing = True
                fist_fired   = False

                if was_pinching:
                    overlay.end_stroke()
                    was_pinching = False

                sx = smoother_x.update(landmarks[INDEX_TIP][0])
                sy = smoother_y.update(landmarks[INDEX_TIP][1])
                overlay.set_spotlight_enabled(True)
                overlay.set_dot(int(sx * SCREEN_W), int(sy * SCREEN_H))

            elif detector.is_pointing(landmarks):
                mode         = "LASER"
                was_pointing = True
                fist_fired   = False

                if was_pinching:
                    overlay.end_stroke()
                    was_pinching = False

                sx = smoother_x.update(landmarks[INDEX_TIP][0])
                sy = smoother_y.update(landmarks[INDEX_TIP][1])
                overlay.set_spotlight_enabled(False)
                overlay.set_dot(int(sx * SCREEN_W), int(sy * SCREEN_H))

            elif detector.is_fist(landmarks):
                mode = "FIST"

                if was_pinching:
                    overlay.end_stroke()
                    was_pinching = False

                overlay.hide_dot()
                smoother_x.reset()
                smoother_y.reset()

                if not fist_fired and overlay.has_annotations():
                    overlay.clear_annotations()
                    last_action = "CLEARED"
                fist_fired = True

            else:
                mode       = "navigation"
                fist_fired = False

                if was_pinching:
                    overlay.end_stroke()
                    was_pinching = False

                overlay.hide_dot()
                smoother_x.reset()
                smoother_y.reset()

                if was_pointing:
                    detector.reset()
                    was_pointing = False

                swipe = detector.detect_swipe(landmarks)
                if swipe == 'swipe_right':
                    pyautogui.press('right')
                    last_action = 'SWIPE RIGHT'
                elif swipe == 'swipe_left':
                    pyautogui.press('left')
                    last_action = 'SWIPE LEFT'

        else:
            if was_pinching:
                overlay.end_stroke()
            detector.reset()
            smoother_x.reset()
            smoother_y.reset()
            overlay.set_spotlight_enabled(False)
            overlay.hide_dot()
            was_pointing = False
            was_pinching = False
            fist_fired   = False

        if tracker.hand_count >= 2:
            if not overlay._confetti_active:
                overlay.start_confetti()
                last_action = "CONFETTI!"
        else:
            if overlay._confetti_active:
                overlay.stop_confetti()

        overlay.tick_confetti()

        draw_debug(annotated, mode, last_action, fingers)
        cv2.imshow("Gesture Presenter", annotated)
        app.processEvents()

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    overlay.hide()
    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
