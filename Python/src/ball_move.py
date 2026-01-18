import cv2
import serial
import time
import os
import platform
from datetime import datetime


# --------------------------------------------------
# auto deteksi os
# --------------------------------------------------
def detect_serial_port():
    system = platform.system()

    # menggunakan Windows
    if system == "Windows":
        return "COM4"

    # menggunakan macOS
    elif system == "Darwin":
        return "/dev/cu.usbmodem11401"

    # menggunakan Linux
    else:
        return "/dev/ttyUSB0"


# port serial dan baudrate arduibo
SERIAL_PORT = detect_serial_port()
BAUD = 9600

# akses koneksi serial ke Arduino
arduino = serial.Serial(SERIAL_PORT, BAUD, timeout=0.1)
time.sleep(2)

print(f"[INFO] Serial connected on {SERIAL_PORT}")


# --------------------------------------------------
# konfig folder model CHOCO
# --------------------------------------------------
BASE = os.path.dirname(os.path.dirname(__file__))
MODEL_PB = os.path.join(BASE, "models/ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb")
MODEL_PBTXT = os.path.join(BASE, "models/ssd_mobilenet_v2_coco_2018_03_29.pbtxt")

# --------------------------------------------------
# load model SSD MobileNet COCO
# model ini digunakan untuk mendeteksi objek bola
# --------------------------------------------------
net = cv2.dnn.readNetFromTensorflow(MODEL_PB, MODEL_PBTXT)


# --------------------------------------------------
# aktifkan kamera (webcam)
# --------------------------------------------------
cap = cv2.VideoCapture(0) # 1 jika pakai webcam eksternal


# width frame kamera yang digunakan
FRAME_W = 870

# ambang batas confidence deteksi bola
CONF_TH = 0.35

# interval pengiriman data ke Arduino (detik)
SEND_RATE = 0.05

print("=== SSD BALL TRACKING (LEFT / CENTER / RIGHT) ===")

# --------------------------------------------------
# program utama (infinity loop)
# --------------------------------------------------
while True:

    # mengambil satu frame dari kamera
    ret, frame = cap.read()
    if not ret:
        break

    # mengubah ukuran frame agar konsisten
    frame = cv2.resize(
        frame,
        (FRAME_W, int(frame.shape[0] * FRAME_W / frame.shape[1]))
    )

    # mendapatkan tinggi dan lebar frame
    h, w = frame.shape[:2]


    # --------------------------------------------------
    # menentukan batas zona kiri, tengah, dan kanan
    # --------------------------------------------------
    left_bound = w // 3
    right_bound = 2 * w // 3


    # menggambar garis pembatas zona pada layar
    cv2.line(frame, (left_bound, 0), (left_bound, h), (255, 255, 0), 1)
    cv2.line(frame, (right_bound, 0), (right_bound, h), (255, 255, 0), 1)

    # menambahkan teks pada layar
    cv2.putText(frame, "LEFT", (left_bound // 2 - 30, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    cv2.putText(frame, "CENTER", (left_bound + 40, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    cv2.putText(frame, "RIGHT", (right_bound + 40, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)


    # --------------------------------------------------
    # preprocessing frame sebelum masuk ke SSD
    # --------------------------------------------------
    blob = cv2.dnn.blobFromImage(
        frame,
        size=(300, 300),
        swapRB=True,
        crop=False
    )

    # memberikan blob (binary) ke model SSD
    net.setInput(blob)

    # eksekusi proses deteksi objek
    detections = net.forward()


    # variabel default jika bola tidak terdeteksi
    ball_x = -1
    zone = "NONE"


    # --------------------------------------------------
    # loop untuk membaca semua hasil deteksi SSD
    # --------------------------------------------------
    for i in range(detections.shape[2]):

        # confidence hasil deteksi
        conf = float(detections[0, 0, i, 2])

        # ID class objek yang terdeteksi
        class_id = int(detections[0, 0, i, 1])

        # hanya mengambil objek bola (sports ball = class 37)
        if class_id == 37 and conf > CONF_TH:

            # aambil koordinat bounding box
            box = detections[0, 0, i, 3:7] * [w, h, w, h]
            x1, y1, x2, y2 = box.astype(int)

            # menghitung posisi tengah bola pada sumbu X
            ball_x = (x1 + x2) // 2


            # --------------------------------------------------
            # menentukan zone position bola
            # --------------------------------------------------
            if ball_x < left_bound:
                zone = "LEFT"
            elif ball_x > right_bound:
                zone = "RIGHT"
            else:
                zone = "CENTER"


            # drawing bounding box bola
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # drawing titik tengah bola
            cv2.circle(frame, (ball_x, (y1 + y2) // 2), 5, (0, 0, 255), -1)

            # show label bola dan zonanya
            cv2.putText(frame, f"BALL ({zone})",
                        (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        2)

            # log deteksi di terminal
            print(
                f"[{datetime.now().strftime('%H:%M:%S')}] "
                f"BALL x={ball_x} ZONE={zone}"
            )

            # bola hanya terdeteksi satu
            break


    # --------------------------------------------------
    # kirim posisi X (bola) ke Arduino
    # --------------------------------------------------
    arduino.write(f"{ball_x}\n".encode())


    # menampilkan hasil deteksi ke layar
    cv2.imshow("SSD Ball Zones", frame)

    # keluar dari program jika tombol ESC ditekan
    if cv2.waitKey(1) == 27:
        break

    # memberi jeda agar pengiriman data stabil
    time.sleep(SEND_RATE)


# --------------------------------------------------
# clearing resource setelah program selesai
# --------------------------------------------------
cap.release()
cv2.destroyAllWindows()
