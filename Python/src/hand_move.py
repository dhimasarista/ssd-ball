import cv2
import mediapipe as mp
import serial
import time

# === SERIAL ===
ser = serial.Serial("/dev/cu.usbmodem11401", 115200, timeout=0.1)
time.sleep(2)

# === MEDIAPIPE ===
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

cap = cv2.VideoCapture(0)

DEAD_ZONE = 40  # pixel

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)  # mirror natural
    h, w = frame.shape[:2]
    frame_center_x = w // 2

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]

        xs = [int(lm.x * w) for lm in hand.landmark]
        hand_center_x = sum(xs) // len(xs)

        diff = hand_center_x - frame_center_x

        if diff < -DEAD_ZONE:
            cmd = "LEFT\n"
        elif diff > DEAD_ZONE:
            cmd = "RIGHT\n"
        else:
            cmd = "CENTER\n"

        ser.write(cmd.encode("ascii"))

        # debug visual
        cv2.line(frame, (frame_center_x, 0), (frame_center_x, h), (255,0,0), 1)
        cv2.circle(frame, (hand_center_x, h//2), 8, (0,255,0), -1)
        cv2.putText(frame, cmd.strip(), (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.imshow("Hand Control", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
