from collections import deque
import time
import cv2 as cv

# Hazır video dosyası kullandım 
KAYNAK = "videolar/hilal_yelekci.mp4"

# OpenCV'nin hazır yüz tanıma (Haar Cascade) fonksiyonu 
cascade_path = cv.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv.CascadeClassifier(cascade_path)

if face_cascade.empty():
    raise RuntimeError("Haar Cascade XML dosyası yüklenemedi!")

cap = cv.VideoCapture(KAYNAK)

# Son 60 merkez noktayı tutacak kuyruk
merkez_noktalar = deque(maxlen=60)

# Yüz tespit sayacı için başlangıç zamanı
tespit_baslangic = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    h_frame, w_frame, _ = frame.shape
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

    # Yüz tespiti
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60),
    )

    if len(faces) > 0:
        # Yüz ilk kez tespit edildiyse sayacı başlat
        if tespit_baslangic is None:
            tespit_baslangic = time.perf_counter()

        gecen_sure = time.perf_counter() - tespit_baslangic

        # En büyük yüzü seç
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

        # Bounding box çiz
        cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Merkez koordinatları hesapla ve işaretle
        cx = x + w // 2
        cy = y + h // 2
        cv.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
        merkez_noktalar.append((cx, cy))

        # Sol üst köşe: merkez koordinatları
        merkez_yazi = f"Merkez: ({cx}, {cy})"
        cv.putText(
            frame,
            merkez_yazi,
            (15, 35),
            cv.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 0),
            2,
        )

        # Sağ üst köşe: aktif tespit süresi
        sure_yazi = f"Sure: {gecen_sure:.1f}s"
        sure_renk = (0, 255, 255)
    else:
        # Yüz kaybolduğunda sayacı sıfırla
        tespit_baslangic = None
        sure_yazi = "Sure: 0.0s"
        sure_renk = (180, 180, 180)

    # Sağ üst köşeye süreyi yazdır
    (text_w, _), _ = cv.getTextSize(sure_yazi, cv.FONT_HERSHEY_SIMPLEX, 0.75, 2)
    cv.putText(
        frame,
        sure_yazi,
        (w_frame - text_w - 15, 35),
        cv.FONT_HERSHEY_SIMPLEX,
        0.75,
        sure_renk,
        2,
    )

    # Son 60 merkez noktayı çizgilerle birleştir
    for i in range(1, len(merkez_noktalar)):
        kalinlik = max(1, int((i / len(merkez_noktalar)) * 4))
        cv.line(
            frame,
            merkez_noktalar[i - 1],
            merkez_noktalar[i],
            (255, 0, 255),
            kalinlik,
        )

    cv.imshow("Yuz Takip Uygulamasi", frame)

    # 'q' veya 'd' tuşuna basılırsa çık
    tus = cv.waitKey(25) & 0xFF
    if tus == ord("q") or tus == ord("d"):
        break

cap.release()
cv.destroyAllWindows()