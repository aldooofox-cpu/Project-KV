import threading
import time
import cv2
import mediapipe as mp
from flask import Flask, Response, jsonify, render_template

app = Flask(__name__)

# MediaPipe Hands setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.6,
)

# Shared state for latest detection
state_lock = threading.Lock()
latest_state = {
    "count": 0,
    "detected": False,
    "hand_label": None,
}


def count_fingers(hand_landmarks, hand_label: str) -> int:
    """Count raised fingers (0-5) from MediaPipe hand landmarks."""
    landmarks = hand_landmarks.landmark
    fingers_up = 0

    # Thumb: compare tip (4) and IP joint (3) along X-axis based on handedness.
    # Note: frame is flipped horizontally (mirror view), so Left/Right logic is mirrored.
    thumb_tip_x = landmarks[4].x
    thumb_ip_x = landmarks[3].x
    if hand_label == "Right":
        if thumb_tip_x < thumb_ip_x:
            fingers_up += 1
    else:
        if thumb_tip_x > thumb_ip_x:
            fingers_up += 1

    # Other 4 fingers: compare tip (8, 12, 16, 20) with PIP joint (6, 10, 14, 18) along Y-axis
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    for tip_id, pip_id in zip(finger_tips, finger_pips):
        if landmarks[tip_id].y < landmarks[pip_id].y:
            fingers_up += 1

    return min(max(fingers_up, 0), 5)


def generate_frames():
    """Capture webcam frames, run hand detection, and yield MJPEG bytes."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        # Yield a placeholder error frame if webcam is unavailable
        import numpy as np

        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(
            frame,
            "Kamera tidak ditemukan",
            (130, 240),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 0, 255),
            2,
        )
        _, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()
        while True:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
            )
            time.sleep(0.5)

    try:
        while True:
            success, frame = cap.read()
            if not success:
                time.sleep(0.05)
                continue

            # Flip horizontally for natural mirror view
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)

            count = 0
            detected = False
            hand_label = None

            if results.multi_hand_landmarks and results.multi_handedness:
                hand_landmarks = results.multi_hand_landmarks[0]
                hand_label = results.multi_handedness[0].classification[0].label
                count = count_fingers(hand_landmarks, hand_label)
                detected = True

                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style(),
                )

            with state_lock:
                latest_state["count"] = count
                latest_state["detected"] = detected
                latest_state["hand_label"] = hand_label

            _, buffer = cv2.imencode(".jpg", frame)
            frame_bytes = buffer.tobytes()
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
            )
    finally:
        cap.release()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/finger_count")
def finger_count():
    with state_lock:
        return jsonify(latest_state)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
