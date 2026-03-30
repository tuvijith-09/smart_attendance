from flask import Flask, request, jsonify
import os
from face_service import recognize_faces

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/recognize", methods=["POST"])
def recognize():

    files = request.files.getlist("file")

    if not files:
        return jsonify({"error": "No files uploaded"}), 400

    final_recognized = []
    total_faces = 0
    unknown_count = 0

    for file in files:

        if file.filename == "":
            continue

        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        print("Processing:", filepath)

        result = recognize_faces(filepath)

        final_recognized.extend(result["recognized_prns"])
        total_faces += result["total_faces"]
        unknown_count += result["unknown_count"]

    final_recognized = list(set(final_recognized))

    return jsonify({
        "recognized_prns": final_recognized,
        "unknown_count": unknown_count,
        "total_faces": total_faces
    })


if __name__ == "__main__":
    app.run(debug=True)