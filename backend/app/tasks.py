from celery import Celery
from .models import File
from .utils import file_parser, search_tool
import os

celery = Celery("tasks", broker=os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0"))

@celery.task(bind=True)
def process_file(self, file_id):
    from . import db
    from .models import File
    f = File.query.get(file_id)
    if not f:
        return {"success": False, "error": "File not found"}

    try:
        text = file_parser.parse_file(f.storage_path, f.mime_type)
        # In mid-level, we just store extracted text in a temp file for now
        out_txt = f.storage_path + ".txt"
        with open(out_txt, "w", encoding="utf-8") as fh:
            fh.write(text)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

@celery.task(bind=True)
def async_search(self, file_id, keyword=None, pattern=None):
    from .models import File
    f = File.query.get(file_id)
    text = file_parser.parse_file(f.storage_path, f.mime_type)
    if pattern:
        results = search_tool.regex_search(text, pattern)
    else:
        results = search_tool.keyword_search(text, keyword)
    return results
