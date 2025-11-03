from flask import Blueprint, request, jsonify
from ..models import File, Job
from .. import db
from ..utils import search_tool
from ..tasks import async_search

search_bp = Blueprint("search_bp", __name__)

@search_bp.route("/search", methods=["POST"])
def search_file():
    data = request.get_json()
    file_id = data.get("file_id")
    keyword = data.get("keyword")
    pattern = data.get("pattern")
    async_flag = data.get("async", False)

    f = File.query.get(file_id)
    if not f:
        return jsonify({"success": False, "error": "File not found"}), 404

    if async_flag:
        job = async_search.delay(file_id, keyword, pattern)
        return jsonify({"success": True, "job_id": job.id})

    from ..utils.file_parser import parse_file
    text = parse_file(f.storage_path, f.mime_type)

    if pattern:
        results = search_tool.regex_search(text, pattern)
    else:
        results = search_tool.keyword_search(text, keyword)

    return jsonify({"success": True, "results": results})

@search_bp.route("/jobs/<job_id>", methods=["GET"])
def get_job(job_id):
    from celery.result import AsyncResult
    res = AsyncResult(job_id)
    if res.state == "PENDING":
        return jsonify({"status": "PENDING"})
    elif res.state == "SUCCESS":
        return jsonify({"status": "SUCCESS", "result": res.result})
    else:
        return jsonify({"status": res.state})
