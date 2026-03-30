import os
import cv2
import numpy as np
import pickle
from mtcnn import MTCNN
from keras_facenet import FaceNet
from scipy.spatial.distance import cosine

# ---------------- SETTINGS ----------------
KNOWN_FACES_DIR = "known_faces"
EMBEDDINGS_FILE = "embeddings.pkl"

THRESHOLD = 0.65
MARGIN = 0.02

# Twin PRNs (ambiguity check only for them)
TWIN_PRNS = ["24070122140", "24070122141"]

# ---------------- MODELS -----------------
detector = MTCNN()
embedder = FaceNet()

# ---------------- LOAD OR CREATE EMBEDDINGS ----------------
if os.path.exists(EMBEDDINGS_FILE):

    print("Loading saved embeddings...")
    with open(EMBEDDINGS_FILE, "rb") as f:
        data = pickle.load(f)
        known_embeddings = data["embeddings"]
        known_names = data["names"]

else:

    print("Creating embeddings from known_faces...")

    known_embeddings = []
    known_names = []

    for person_prn in os.listdir(KNOWN_FACES_DIR):

        person_path = os.path.join(KNOWN_FACES_DIR, person_prn)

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

            if face.shape[0] < 50 or face.shape[1] < 50:
                continue

            face = cv2.resize(face, (160, 160))
            face = np.expand_dims(face, axis=0)

            embedding = embedder.embeddings(face)[0]

            known_embeddings.append(embedding)
            known_names.append(person_prn)

    with open(EMBEDDINGS_FILE, "wb") as f:
        pickle.dump({
            "embeddings": known_embeddings,
            "names": known_names
        }, f)

    print("Embeddings saved.")

print("Known identities loaded:", list(set(known_names)))


# ---------------- RECOGNITION FUNCTION ----------------
def recognize_faces(image_path):

    img = cv2.imread(image_path)

    if img is None:
        return {
            "recognized_prns": [],
            "unknown_count": 0,
            "total_faces": 0
        }

    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    faces = detector.detect_faces(rgb)

    total_faces = len(faces)
    unknown_count = 0

    recognized_prns = set()

    print("\nProcessing image:", image_path)
    print("Total faces detected:", total_faces)

    for face in faces:

        x, y, w, h = face['box']
        x, y = abs(x), abs(y)

        face_img = rgb[y:y+h, x:x+w]

        # Skip very small faces
        if face_img.shape[0] < 50 or face_img.shape[1] < 50:
            print("Skipped tiny face")
            continue

        face_img = cv2.resize(face_img, (160, 160))
        face_img = np.expand_dims(face_img, axis=0)

        embedding = embedder.embeddings(face_img)[0]

        # Compare with all stored embeddings
        distances = [cosine(embedding, ref) for ref in known_embeddings]

        # Sort distances
        sorted_indices = np.argsort(distances)

        best_idx = sorted_indices[0]
        second_best_idx = sorted_indices[1]

        best_distance = distances[best_idx]
        second_best_distance = distances[second_best_idx]

        best_match_prn = known_names[best_idx]

        print("Best Match:", best_match_prn)
        print("Best Distance:", round(best_distance, 4))
        print("Second Best Distance:", round(second_best_distance, 4))
        print("----------------------")

        if best_distance < THRESHOLD:

            # Apply ambiguity check ONLY for twins
            if best_match_prn in TWIN_PRNS:

                difference = second_best_distance - best_distance

                if difference < MARGIN:
                    print("Ambiguous twin face detected")
                    unknown_count += 1
                else:
                    recognized_prns.add(best_match_prn)

            else:
                # Normal students → directly mark present
                recognized_prns.add(best_match_prn)

        else:

            print("Unknown face detected")
            unknown_count += 1

    return {
        "recognized_prns": list(recognized_prns),
        "unknown_count": unknown_count,
        "total_faces": total_faces
    }