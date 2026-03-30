import os
import cv2
import numpy as np
from mtcnn import MTCNN
from keras_facenet import FaceNet
from scipy.spatial.distance import cosine
from collections import defaultdict

# ---------------- SETTINGS ----------------
# ---------------- SETTINGS ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

KNOWN_FACES_DIR = os.path.join(BASE_DIR, "known_faces")
IMAGE_NAME = os.path.join(BASE_DIR, "group3.jpg")

THRESHOLD = 0.55
DISPLAY_SCALE = 0.6
# ---------------- MODELS -----------------
detector = MTCNN()
embedder = FaceNet()

# ---------------- LOAD KNOWN FACES ----------------
person_embeddings = defaultdict(list)

for person_name in os.listdir(KNOWN_FACES_DIR):
    person_path = os.path.join(KNOWN_FACES_DIR, person_name)

    if not os.path.isdir(person_path):
        continue

    for img_name in os.listdir(person_path):
        img_path = os.path.join(person_path, img_name)
        img = cv2.imread(img_path)
        if img is None:
            continue

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        faces = detector.detect_faces(rgb)
        if not faces:
            continue

        x, y, w, h = faces[0]['box']
        x, y = abs(x), abs(y)
        face = rgb[y:y+h, x:x+w]

        face = cv2.resize(face, (160, 160))
        face = np.expand_dims(face, axis=0)

        embedding = embedder.embeddings(face)[0]
        person_embeddings[person_name].append(embedding)

# Average embeddings per person (IMPORTANT FIX)
known_embeddings = []
known_names = []

for name, embeddings in person_embeddings.items():
    avg_embedding = np.mean(embeddings, axis=0)
    known_embeddings.append(avg_embedding)
    known_names.append(name)

print("Known identities loaded:", known_names)

# ---------------- LOAD GROUP IMAGE ----------------
img = cv2.imread(IMAGE_NAME)
if img is None:
    print("Image not found:", IMAGE_NAME)
    exit()

rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
faces = detector.detect_faces(rgb)

print("Total faces detected:", len(faces))

# ---------------- RECOGNITION ----------------
for face in faces:
    x, y, w, h = face['box']
    x, y = abs(x), abs(y)

    face_img = rgb[y:y+h, x:x+w]
    face_img = cv2.resize(face_img, (160, 160))
    face_img = np.expand_dims(face_img, axis=0)

    embedding = embedder.embeddings(face_img)[0]

    distances = [cosine(embedding, ref) for ref in known_embeddings]
    best_idx = np.argmin(distances)
    best_distance = distances[best_idx]

    if best_distance < THRESHOLD:
        name = known_names[best_idx]
    else:
        name = "Unknown"

    cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
    cv2.putText(
        img,
        name,
        (x, y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

# ---------------- DISPLAY (FULL IMAGE FIX) ----------------
img = cv2.resize(img, None, fx=DISPLAY_SCALE, fy=DISPLAY_SCALE)
cv2.namedWindow("Face Recognition", cv2.WINDOW_NORMAL)
cv2.imshow("Face Recognition", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
