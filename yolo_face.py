from ultralytics import YOLO
import cv2

print("✅ Program started")

# Load YOLOv8 face model
model = YOLO("yolov8n-face.pt")
print("✅ Model loaded")

# Read image
img = cv2.imread("group.jpg")
if img is None:
    print("❌ Image not found")
    exit()

print("✅ Image loaded:", img.shape)

# Run detection
results = model(img)
print("✅ Detection done")

# Count faces
face_count = 0

for r in results:
    if r.boxes is not None:
        face_count = len(r.boxes)
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])

            if conf > 0.3:  # confidence threshold
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(
                    img,
                    f"{conf*100:.1f}%",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )

print("👤 Faces detected:", face_count)

# SHOW IMAGE (FORCED)
cv2.namedWindow("YOLO Face Detection", cv2.WINDOW_NORMAL)
cv2.imshow("YOLO Face Detection", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
