import os
import cv2
import numpy as np
from mtcnn import MTCNN
from keras_facenet import FaceNet

# Initialize models
detector = MTCNN()
embedder = FaceNet()

KNOWN_FACES_DIR = "known_faces"

known_embeddings = []
known_names = []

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

        if len(faces) == 0:
            continue

        x, y, w, h = faces[0]['box']
        x, y = abs(x), abs(y)
        face = rgb[y:y+h, x:x+w]

        face = cv2.resize(face, (160, 160))
        face = np.expand_dims(face, axis=0)

        embedding = embedder.embeddings(face)[0]

        known_embeddings.append(embedding)
        known_names.append(person_name)

print("Known faces loaded:", len(known_embeddings))
