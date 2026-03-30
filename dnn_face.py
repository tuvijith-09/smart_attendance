import cv2

# Load DNN face detector
net = cv2.dnn.readNetFromCaffe(
    "deploy.prototxt",
    "res10_300x300_ssd_iter_140000.caffemodel"
)

# Read image
img = cv2.imread("group.jpg")

if img is None:
    print("Image not found")
    exit()

(h, w) = img.shape[:2]

# Prepare blob
blob = cv2.dnn.blobFromImage(
    cv2.resize(img, (300, 300)),
    scalefactor=1.0,
    size=(300, 300),
    mean=(104.0, 177.0, 123.0),
    swapRB=True,
    crop=False
)


net.setInput(blob)
detections = net.forward()

# Loop over detections
for i in range(detections.shape[2]):
    confidence = detections[0, 0, i, 2]

    if confidence > 0.2:  # confidence threshold
        box = detections[0, 0, i, 3:7] * [w, h, w, h]
        (x1, y1, x2, y2) = box.astype("int")

        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        text = f"{confidence*100:.1f}%"
        cv2.putText(img, text, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

cv2.imshow("DNN Face Detection", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
