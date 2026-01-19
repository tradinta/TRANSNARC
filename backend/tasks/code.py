import os
import json
import polib
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

def process_code_task(file_path: str, job_id: str, celery_task):
    """
    1. Detect Format (PO, JSON, XML)
    2. Extract Strings
    3. Translate (Mocked)
    4. Save new file
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    celery_task.update_state(state='PROGRESS', meta={'step': f'Parsing {ext.upper()} file...', 'progress': 10})
    
    try:
        if ext in [".po", ".pot"]:
            return process_po(file_path, job_id, celery_task)
        elif ext == ".json":
            return process_json(file_path, job_id, celery_task)
        else:
            celery_task.update_state(state='FAILURE', meta={'error': 'Unsupported code format'})
            raise ValueError(f"Unsupported format: {ext}")
            
    except Exception as e:
        logger.error(f"Code Localizer Error: {e}")
        raise e

def process_po(file_path, job_id, celery_task):
    po = polib.pofile(file_path)
    total = len(po)
    
    celery_task.update_state(state='PROGRESS', meta={'step': 'Translating gettext entries...', 'progress': 20})
    
    for i, entry in enumerate(po):
        if not entry.translated():
            # Mock Translation: Just wrap original
            entry.msgstr = f"[TR] {entry.msgid}"
        
        if i % 10 == 0:
             progress = 20 + int((i / total) * 60)
             celery_task.update_state(state='PROGRESS', meta={'step': 'Localizing...', 'progress': progress})
             
    base_name = os.path.splitext(file_path)[0]
    out_path = f"{base_name}_es.po" # Mock target language: Spanish
    po.save(out_path)
    
    return {
        "status": "completed",
        "type": "code",
        "output_file": os.path.basename(out_path)
    }

def process_json(file_path, job_id, celery_task):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    celery_task.update_state(state='PROGRESS', meta={'step': 'Traversing JSON tree...', 'progress': 30})
    
    # Naive recursive translation
    translated_data = localize_json(data)
    
    base_name = os.path.splitext(file_path)[0]
    out_path = f"{base_name}_es.json"
    
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(translated_data, f, indent=2)
        
    return {
        "status": "completed",
        "type": "code",
        "output_file": os.path.basename(out_path)
    }

def localize_json(data):
    if isinstance(data, dict):
        return {k: localize_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [localize_json(i) for i in data]
    elif isinstance(data, str):
        return f"[TR] {data}"
    else:
        return data
