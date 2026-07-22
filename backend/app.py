import os
from flask import Flask
from flask_cors import CORS
from api.upload import upload_bp
from api.predict import predict_bp
from api.report import report_bp


def create_app():
    app = Flask(__name__)
    root_folder = os.path.dirname(os.path.abspath(__file__))
    upload_folder = os.path.join(root_folder, "uploads")
    os.makedirs(upload_folder, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = upload_folder
    app.config["REPORT_FOLDER"] = os.path.join(root_folder, "reports")
    os.makedirs(app.config["REPORT_FOLDER"], exist_ok=True)

    CORS(app)
    app.register_blueprint(upload_bp, url_prefix="/api")
    app.register_blueprint(predict_bp, url_prefix="/api")
    app.register_blueprint(report_bp, url_prefix="/api")

    @app.route("/api/status", methods=["GET"])
    def status():
        return {"status": "ok", "message": "AI Data Leakage Detection backend is running"}

    return app


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5001))
    create_app().run(host="0.0.0.0", port=port, debug=True)
