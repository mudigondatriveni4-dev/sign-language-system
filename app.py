from flask import Flask, render_template, Response
import cv2
import mediapipe as mp
import math

app = Flask(__name__)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)

def calculate_angle(a, b, c):
    angle = math.degrees(
        math.atan2(c.y - b.y, c.x - b.x) -
        math.atan2(a.y - b.y, a.x - b.x)
    )
    angle = abs(angle)
    if angle > 180:
        angle = 360 - angle
    return angle


def is_finger_open(lm, mcp, pip, tip):
    angle = calculate_angle(lm[mcp], lm[pip], lm[tip])
    if angle > 160 and lm[tip].y < lm[0].y:
        return 1
    return 0


def generate_frames():

    while True:

        success, img = cap.read()
        if not success:
            break

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        result = hands.process(img_rgb)

        gesture_text = "No Hand"

        if result.multi_hand_landmarks:

            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    img,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                lm = hand_landmarks.landmark
                fingers = []

                # Thumb
                angle_thumb = calculate_angle(lm[2], lm[3], lm[4])
                fingers.append(1 if angle_thumb > 150 else 0)

                # Index
                fingers.append(is_finger_open(lm, 5, 6, 8))

                # Middle
                fingers.append(is_finger_open(lm, 9, 10, 12))

                # Ring
                fingers.append(is_finger_open(lm, 13, 14, 16))

                # Pinky
                fingers.append(is_finger_open(lm, 17, 18, 20))

                # Gesture mapping (21 gestures)

                if fingers == [0,0,0,0,0]:
                    gesture_text = "HELLO"

                elif fingers == [1,1,1,1,1]:
                    gesture_text = "THANK YOU"

                elif fingers == [0,1,0,0,0]:
                    gesture_text = "YES"

                elif fingers == [0,1,1,0,0]:
                    gesture_text = "NO"

                elif fingers == [1,0,0,0,0]:
                    gesture_text = "PLEASE"

                elif fingers == [0,0,1,0,0]:
                    gesture_text = "SORRY"

                elif fingers == [0,0,0,1,0]:
                    gesture_text = "HELP"

                elif fingers == [0,0,0,0,1]:
                    gesture_text = "STOP"

                elif fingers == [1,1,0,0,0]:
                    gesture_text = "GOOD"

                elif fingers == [1,0,0,1,0]:
                    gesture_text = "BAD"

                elif fingers == [1,1,1,0,0]:
                    gesture_text = "I NEED WATER"

                elif fingers == [1,0,1,0,1]:
                    gesture_text = "I NEED HELP"

                elif fingers == [0,1,1,1,0]:
                    gesture_text = "I AM FINE"

                elif fingers == [1,0,1,1,0]:
                    gesture_text = "I AM NOT FEELING WELL"

                elif fingers == [0,1,0,1,0]:
                    gesture_text = "CALL DOCTOR"

                elif fingers == [1,1,0,1,1]:
                    gesture_text = "OPEN THE DOOR"

                elif fingers == [0,1,1,0,1]:
                    gesture_text = "CLOSE THE DOOR"

                elif fingers == [1,0,0,1,1]:
                    gesture_text = "WHERE IS WASHROOM"

                elif fingers == [0,1,1,1,1]:
                    gesture_text = "I AM HUNGRY"

                elif fingers == [1,1,1,1,0]:
                    gesture_text = "I AM THIRSTY"

                else:
                    gesture_text = "UNKNOWN"

        cv2.putText(
            img,
            gesture_text,
            (20,50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )

        ret, buffer = cv2.imencode('.jpg', img)
        frame = buffer.tobytes()
    
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)