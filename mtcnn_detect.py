import cv2
from mtcnn import MTCNN

# Initialize detector
detector = MTCNN()

# Read image
img = cv2.imread("group.jpg")
if img is None:
    print("group.jpg not found")
    exit()

# Convert BGR to RGB
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# Detect faces
faces = detector.detect_faces(rgb)

print(f"Total faces detected: {len(faces)}")

# Draw bounding boxes
for face in faces:
    x, y, w, h = face['box']
    x, y = abs(x), abs(y)

    cv2.rectangle(
        img,
        (x, y),
        (x + w, y + h),
        (0, 255, 0),
        2
    )

# Show output
cv2.imshow("MTCNN Face Detection", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
