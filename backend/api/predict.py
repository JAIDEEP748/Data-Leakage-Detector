import os
from flask import Blueprint, request, jsonify, current_app
from utils.helper import load_dataset, get_upload_path
from ml.predictor import analyze_leakage

predict_bp = Blueprint("predict", __name__)


@predict_bp.route("/predict", methods=["POST"])
def predict():
    request_data = request.get_json() or {}
    filename = request_data.get("filename")
    if not filename:
        return jsonify({"error": "filename is required"}), 400

    file_path = get_upload_path(current_app.config["UPLOAD_FOLDER"], filename)
    if not file_path or not os.path.isfile(file_path):
        return jsonify({"error": "Uploaded file not found"}), 404

    try:
        dataset = load_dataset(file_path)
        result = analyze_leakage(dataset, request_data.get("target_column"))
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(result), 200


@predict_bp.route("/columns", methods=["POST"])
def dataset_columns():
    request_data = request.get_json() or {}
    filename = request_data.get("filename")
    file_path = get_upload_path(current_app.config["UPLOAD_FOLDER"], filename)
    if not file_path or not os.path.isfile(file_path):
        return jsonify({"error": "Uploaded file not found"}), 404

    try:
        dataset = load_dataset(file_path)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"columns": [str(column) for column in dataset.columns]}), 200
