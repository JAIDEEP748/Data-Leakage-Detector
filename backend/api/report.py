import io
import os
from flask import Blueprint, request, jsonify, current_app, send_file, send_from_directory
from utils.helper import load_dataset, get_upload_path
from reports.pdf_report import build_pdf_report
from ml.predictor import analyze_leakage
from ml.feature_engineering import build_features
import json
import time

report_bp = Blueprint("report", __name__)


def _get_dataset_and_filename(request_data):
    filename = request_data.get("filename")
    if not filename:
        return None, (jsonify({"error": "filename is required"}), 400)

    file_path = get_upload_path(current_app.config["UPLOAD_FOLDER"], filename)
    if not file_path or not os.path.isfile(file_path):
        return None, (jsonify({"error": "Uploaded file not found"}), 404)

    try:
        dataset = load_dataset(file_path)
    except (ValueError, TypeError) as error:
        return None, (jsonify({"error": str(error)}), 400)
    target_column = request_data.get("target_column")
    if target_column and target_column not in dataset.columns:
        return None, (jsonify({"error": "Selected target column was not found in the dataset"}), 400)
    return dataset, filename


@report_bp.route("/report", methods=["POST"])
def generate_report():
    request_data = request.get_json() or {}
    result = _get_dataset_and_filename(request_data)
    if result[0] is None:
        return result[1]

    dataset, filename = result
    analysis = analyze_leakage(dataset, request_data.get("target_column"))
    report_path = build_pdf_report(analysis, filename, current_app.config["REPORT_FOLDER"])

    if not os.path.exists(report_path):
        return jsonify({"error": "Report generation failed"}), 500

    return send_file(report_path, as_attachment=True, download_name="leakage_report.pdf")


@report_bp.route("/cleaned", methods=["POST"])
def download_cleaned_dataset():
    request_data = request.get_json() or {}
    result = _get_dataset_and_filename(request_data)
    if result[0] is None:
        return result[1]

    dataset, filename = result
    cleaned = build_features(dataset, target_column=request_data.get("target_column"))
    output = io.StringIO()
    cleaned.to_csv(output, index=False)
    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="cleaned_dataset.csv",
    )


@report_bp.route("/cleaned/save", methods=["POST"])
def save_cleaned_dataset():
    request_data = request.get_json() or {}
    result = _get_dataset_and_filename(request_data)
    if result[0] is None:
        return result[1]

    dataset, filename = result
    cleaned = build_features(dataset, target_column=request_data.get("target_column"))

    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    os.makedirs(cleaned_folder, exist_ok=True)
    base, ext = os.path.splitext(filename)
    safe_name = f"{base}_cleaned.csv"
    save_path = os.path.join(cleaned_folder, safe_name)
    cleaned.to_csv(save_path, index=False)

    return jsonify({"saved": True, "path": save_path, "filename": safe_name}), 200


@report_bp.route('/cleaned/download/<path:filename>', methods=['GET'])
def download_saved_cleaned(filename):
    # Serve files from the uploads/cleaned directory only
    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    if not os.path.isdir(cleaned_folder):
        return jsonify({'error': 'Cleaned folder not found'}), 404

    # Protect against path traversal by using send_from_directory
    try:
        return send_from_directory(cleaned_folder, filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404


@report_bp.route('/cleaned/list', methods=['GET'])
def list_cleaned_files():
    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    if not os.path.isdir(cleaned_folder):
        return jsonify({'files': []}), 200

    files = [f for f in os.listdir(cleaned_folder) if os.path.isfile(os.path.join(cleaned_folder, f))]
    # sort by modification time, newest first
    files.sort(key=lambda x: os.path.getmtime(os.path.join(cleaned_folder, x)), reverse=True)
    return jsonify({'files': files}), 200


def _metadata_path(cleaned_folder):
    return os.path.join(cleaned_folder, 'metadata.json')


def _load_metadata(cleaned_folder):
    meta_path = _metadata_path(cleaned_folder)
    if not os.path.exists(meta_path):
        return {}
    try:
        with open(meta_path, 'r') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_metadata(cleaned_folder, data):
    meta_path = _metadata_path(cleaned_folder)
    try:
        with open(meta_path, 'w') as f:
            json.dump(data, f)
    except Exception:
        pass


@report_bp.route('/cleaned/metadata', methods=['GET'])
def cleaned_metadata():
    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    if not os.path.isdir(cleaned_folder):
        return jsonify({'metadata': {}}), 200

    meta = _load_metadata(cleaned_folder)
    return jsonify({'metadata': meta}), 200


@report_bp.route('/cleaned/delete', methods=['POST'])
def delete_cleaned_file():
    request_data = request.get_json() or {}
    filename = request_data.get('filename')
    if not filename:
        return jsonify({'error': 'filename required'}), 400

    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    file_path = os.path.join(cleaned_folder, filename)
    if not os.path.exists(file_path):
        return jsonify({'error': 'file not found'}), 404

    try:
        os.remove(file_path)
    except Exception as e:
        return jsonify({'error': 'failed to delete file', 'detail': str(e)}), 500

    # remove metadata entry
    meta = _load_metadata(cleaned_folder)
    if filename in meta:
        meta.pop(filename, None)
        _save_metadata(cleaned_folder, meta)

    return jsonify({'deleted': True, 'filename': filename}), 200


@report_bp.route('/cleaned/rename', methods=['POST'])
def rename_cleaned_file():
    request_data = request.get_json() or {}
    old = request_data.get('old_filename')
    new = request_data.get('new_filename')
    if not old or not new:
        return jsonify({'error': 'old_filename and new_filename required'}), 400

    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    old_path = os.path.join(cleaned_folder, old)
    new_path = os.path.join(cleaned_folder, new)
    if not os.path.exists(old_path):
        return jsonify({'error': 'old file not found'}), 404
    if os.path.exists(new_path):
        return jsonify({'error': 'new filename already exists'}), 409

    try:
        os.rename(old_path, new_path)
    except Exception as e:
        return jsonify({'error': 'rename failed', 'detail': str(e)}), 500

    # update metadata
    meta = _load_metadata(cleaned_folder)
    if old in meta:
        meta[new] = meta.pop(old)
    else:
        # create simple metadata if none existed
        meta[new] = {'saved_at': int(time.time()), 'size': os.path.getsize(new_path)}
    _save_metadata(cleaned_folder, meta)

    return jsonify({'renamed': True, 'filename': new}), 200


@report_bp.route('/cleaned/expire', methods=['POST'])
def set_expiry():
    request_data = request.get_json() or {}
    filename = request_data.get('filename')
    days = request_data.get('days')
    if not filename or days is None:
        return jsonify({'error': 'filename and days required'}), 400

    try:
        days = int(days)
    except Exception:
        return jsonify({'error': 'days must be integer'}), 400

    cleaned_folder = os.path.join(current_app.config.get('UPLOAD_FOLDER'), 'cleaned')
    file_path = os.path.join(cleaned_folder, filename)
    if not os.path.exists(file_path):
        return jsonify({'error': 'file not found'}), 404

    expiry_ts = int(time.time()) + days * 86400
    meta = _load_metadata(cleaned_folder)
    entry = meta.get(filename, {})
    entry['expiry'] = expiry_ts
    entry['saved_at'] = entry.get('saved_at', int(os.path.getmtime(file_path)))
    entry['size'] = os.path.getsize(file_path)
    meta[filename] = entry
    _save_metadata(cleaned_folder, meta)

    return jsonify({'expiry_set': True, 'filename': filename, 'expiry': expiry_ts}), 200


@report_bp.route('/cleaned/report', methods=['POST'])
def cleaned_report():
    request_data = request.get_json() or {}
    result = _get_dataset_and_filename(request_data)
    if result[0] is None:
        return result[1]

    dataset, filename = result
    try:
        cleaned, report = build_features(dataset, target_column=request_data.get("target_column"), return_report=True)
    except Exception:
        return jsonify({'error': 'failed to build cleaning report'}), 500

    return jsonify({'filename': filename, 'cleaning_report': report}), 200
