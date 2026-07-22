import os
import json
import pandas as pd
from werkzeug.utils import secure_filename


def save_uploaded_file(file_obj, upload_folder):
    secure_name = secure_filename(file_obj.filename)
    if not secure_name:
        raise ValueError("Invalid filename")
    file_path = os.path.join(upload_folder, secure_name)
    file_obj.save(file_path)
    return file_path


def load_dataset(file_path):
    extension = os.path.splitext(file_path)[1].lower()
    if extension == ".csv":
        return pd.read_csv(file_path)
    if extension in [".xls", ".xlsx"]:
        return pd.read_excel(file_path)
    if extension == ".tsv":
        return pd.read_csv(file_path, sep="\t")
    if extension == ".txt":
        return pd.read_csv(file_path, sep=None, engine="python")
    if extension == ".json":
        try:
            return pd.read_json(file_path)
        except ValueError:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return pd.json_normalize(data)
    if extension == ".parquet":
        return pd.read_parquet(file_path)
    raise ValueError("Unsupported file type")


def get_upload_path(upload_folder, filename):
    if not isinstance(filename, str) or filename != secure_filename(filename):
        return None

    upload_root = os.path.realpath(upload_folder)
    file_path = os.path.realpath(os.path.join(upload_root, filename))
    if os.path.commonpath([upload_root, file_path]) != upload_root:
        return None
    return file_path
