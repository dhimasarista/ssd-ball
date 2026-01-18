## *Deteksi Bola Menggunakan SSD MobileNet dan Kontrol Servo Arduino*

---

## 1. Pendahuluan

Sebuah sistem yang mampu **mendeteksi posisi bola secara real-time menggunakan kamera**, kemudian **menggerakkan motor servo mengikuti posisi bola tersebut**.

Sistem ini dibagi menjadi dua bagian utama:

1. **Vision System (Python + Kamera)**
2. **Control System (Arduino + Servo)**

Python bertugas **seeing and thinking**, sedangkan Arduino bertugas **bergerak**.

---

## 2. Tujuan Sistem

Tujuan dari sistem ini adalah:

* Mendeteksi **bola (sports ball)** menggunakan kamera
* Menentukan posisi bola apakah berada di:

  * **Kiri**
  * **Tengah**
  * **Kanan**
* Menggerakkan **servo motor** mengikuti posisi bola
* Menampilkan **visual bounding box dan zona layar**
* Mengirim data posisi bola dari Python ke Arduino melalui **komunikasi serial**

---

## 3. Arsitektur Sistem

### 3.1 Diagram Alur Sistem (Konseptual)

```
Kamera
  ↓
Python (SSD MobileNet COCO)
  ↓  kirim posisi X bola
Serial Communication (USB)
  ↓
Arduino
  ↓
Servo Motor
```

---

### 3.2 Pembagian Tugas

| Komponen      | Tugas                        |
| ------------- | ---------------------------- |
| Kamera        | Mengambil gambar bola        |
| Python        | Deteksi bola + hitung posisi |
| SSD MobileNet | Mengenali objek bola         |
| Serial        | Mengirim data posisi         |
| Arduino       | Mengontrol servo             |
| Servo         | Bergerak kiri / kanan        |

---

## 4. Konsep Deteksi Bola

### 4.1 Model yang Digunakan

Sistem menggunakan:

* **SSD MobileNet COCO**
* Dataset: **COCO (Common Objects in Context)**

Objek bola pada COCO memiliki:

* **Class ID = 37**
* **Nama = sports ball**

Hanya objek dengan **class 37** yang diproses oleh sistem.

---

### 4.2 Mengapa Menggunakan SSD MobileNet?

* Cepat (real-time)
* Cukup akurat
* Ringan untuk laptop mahasiswa
* Mudah diintegrasikan dengan OpenCV

---

## 5. Pembagian Zona Layar

Layar kamera dibagi menjadi **3 zona vertikal**:

```
|   LEFT   |   CENTER   |   RIGHT   |
```

### Aturan Zona:

* Jika bola di **kiri** → servo bergerak ke kiri
* Jika bola di **tengah** → servo diam
* Jika bola di **kanan** → servo bergerak ke kanan

Zona ini dihitung berdasarkan **posisi X titik tengah bola**.

---

## 6. Alur Kerja Program Python

### 6.1 Langkah Kerja

1. Kamera menangkap frame
2. Frame diproses oleh SSD
3. SSD mendeteksi objek
4. Jika objek = **sports ball (37)**:

   * Hitung posisi X tengah bola
   * Tentukan zona (LEFT / CENTER / RIGHT)
5. Gambar bounding box dan garis zona
6. Kirim posisi X ke Arduino melalui serial
7. Tampilkan log deteksi di terminal

---

## 7. Kode Python (Deteksi Bola)

### Fungsi Utama:

* Deteksi bola
* Menampilkan bounding box
* Membagi zona layar
* Mengirim data ke Arduino

> **Catatan:**
> Python hanya mengirim **angka posisi X**, bukan perintah servo langsung.

---

## 8. Alur Kerja Arduino

### 8.1 Prinsip Kerja

Arduino:

* Menerima nilai posisi X dari Python
* Mengubah nilai X menjadi sudut servo (0–180)
* Menggerakkan servo dengan **pergerakan halus (smoothing)**

Arduino **tidak tahu objek apa yang dilihat kamera**, hanya tahu **posisi angka**.

---

## 9. Kode Arduino (Servo Tracking)

### 9.1 Konfigurasi Servo
| Komponen          | Koneksi                    |
| ----------------- | -------------------------- |
| **Signal Servo**  | **Pin Digital 9** Arduino  |
| **VCC Servo**     | 5V eksternal / 5V Arduino* |
| **GND Servo**     | GND Arduino                |
| **Arduino ke PC** | USB                        |



### 9.2 Prinsip Kontrol:

* Jika bola di kiri → servo ke kiri
* Jika bola di kanan → servo ke kanan
* Jika bola di tengah → servo stabil

### 9.3 Kenapa Tidak Langsung Pakai Delay?

* `delay()` membuat servo patah-patah
* Diganti dengan **update berbasis waktu (`millis`)**

### 9.4 Kode Arduino x Python
```cpp
#include <Servo.h>

Servo myservo;

// ================== KONFIGURASI PIN ==================
const int SERVO_PIN = 9;        // Pin signal servo
const int FRAME_WIDTH = 640;    // Lebar frame kamera (px)

// ================== VARIABEL ==================
int currentPos = 90;            // Posisi awal servo (tengah)
unsigned long lastUpdate = 0;
const unsigned long UPDATE_INTERVAL = 20; // ms

void setup() {
  Serial.begin(9600);

  // Hubungkan servo ke pin
  myservo.attach(SERVO_PIN);

  // Set posisi awal servo
  myservo.write(currentPos);
}

void loop() {

  // Baca data dari Python
  if (Serial.available()) {
    int x = Serial.parseInt();

    if (x >= 0) {
      // Mapping posisi X → sudut servo
      int target = map(x, 0, FRAME_WIDTH, 0, 180);

      // Smoothing agar gerakan halus
      currentPos = currentPos * 0.7 + target * 0.3;
    }
  }

  // Update posisi servo tanpa delay
  if (millis() - lastUpdate >= UPDATE_INTERVAL) {
    myservo.write(currentPos);
    lastUpdate = millis();
  }
}
```
---

## 10. Komunikasi Serial

### Format Data:

```
<posisi_x>\n
```

Contoh:

```
120
320
540
```

### Keuntungan:

* Sederhana
* Cepat
* Mudah debug

---

## 11. Logging dan Debugging

Setiap bola terdeteksi, Python akan mencetak log:

```
[14:22:31] BALL conf=0.82 x=180 ZONE=LEFT
```

Log ini membantu:

* Mengetahui apakah bola terdeteksi
* Mengecek confidence
* Mengetahui zona layar

---

## 12. Kelebihan Sistem

✔ Real-time
✔ Mudah dipahami
✔ Modular (Python ≠ Arduino)
✔ Bisa pakai bola 2D (gambar) dan 3D (fisik)
✔ Cocok untuk mahasiswa

---

## 13. Keterbatasan Sistem

❌ Hanya mendeteksi **bola yang mirip COCO**
❌ Bola kecil sulit terdeteksi
❌ Background ramai menurunkan akurasi
❌ Tidak menghitung jarak (depth)

---

## 14. Pengembangan Lanjutan

Beberapa pengembangan yang bisa dilakukan:

1. **Pan–tilt (2 servo)**
2. **Tracking bola terbesar**
3. **HSV color detection**
4. **Custom training SSD**
5. **Kontrol kecepatan servo adaptif**

---

## 15. Kesimpulan

Sistem ini berhasil:

* Mendeteksi bola menggunakan SSD
* Menentukan posisi bola di layar
* Menggerakkan servo mengikuti bola
* Mengintegrasikan Python dan Arduino secara efektif