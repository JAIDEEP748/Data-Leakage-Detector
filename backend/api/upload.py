import os
from flask import Blueprint, request, current_app, jsonify
from utils.helper import save_uploaded_file

upload_bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {"csv", "xlsx", "xls", "tsv", "txt", "json", "parquet"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@upload_bp.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty file name"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    try:
        file_path = save_uploaded_file(file, current_app.config["UPLOAD_FOLDER"])
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"message": "File uploaded successfully", "filename": os.path.basename(file_path)}), 200
