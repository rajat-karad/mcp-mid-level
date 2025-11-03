import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from ..models import File
from .. import db
from ..tasks import process_file

UPLOAD_DIR = "/data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

upload_bp = Blueprint("upload_bp", __name__)

ALLOWED_EXT = {"txt", "pdf", "docx"}

def allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

@upload_bp.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"success": False, "error": "No file part"}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"success": False, "error": "No selected file"}), 400
    if not allowed(f.filename):
        return jsonify({"success": False, "error": "File type not allowed"}), 400

    fname = secure_filename(f.filename)
    out_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}-{fname}")
    f.save(out_path)

    file_record = File(
        filename=fname,
        storage_path=out_path,
        mime_type=f.mimetype,
        size=os.path.getsize(out_path)
    )
    db.session.add(file_record)
    db.session.commit()

    # Launch async processing
    process_file.delay(file_record.id)

    return jsonify({"success": True, "file_id": file_record.id})
