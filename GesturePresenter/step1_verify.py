import cv2
from hand_tracker import HandTracker
from config import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, INDEX_TIP


def draw_debug_text(frame, text, row, color=(0, 255, 0)):
    y = 30 + row * 30
    cv2.putText(frame, text, (10, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    if not cap.isOpened():
        print(f"ERROR: Cannot open camera at index {CAMERA_INDEX}.")
        return

    tracker = HandTracker()
    print("Camera open. Show your hand. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        landmarks, pixel_lms, annotated = tracker.process(frame)

        if landmarks is not None:
            ix, iy    = pixel_lms[INDEX_TIP]
            nx, ny, _ = landmarks[INDEX_TIP]
            draw_debug_text(annotated, f"Index tip px : ({ix}, {iy})", row=0)
            draw_debug_text(annotated, f"Index tip norm: ({nx:.3f}, {ny:.3f})", row=1)
            draw_debug_text(annotated, "Hand detected", row=2)
        else:
            draw_debug_text(annotated, "No hand detected", row=0, color=(0, 200, 255))

        cv2.imshow("Step 1 - Hand Tracking", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
