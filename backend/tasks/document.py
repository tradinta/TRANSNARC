import os
from docx import Document
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

def process_document_task(file_path: str, job_id: str, celery_task):
    """
    1. Parse Document Structure
    2. Extract Text Blocks
    3. Translate (Mocked for now, implies calling LLM/GoogleTranslate)
    4. Reconstruct Document
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".docx":
        return process_docx(file_path, job_id, celery_task)
    else:
        # Placeholder for PDF/PPTX
        celery_task.update_state(state='PROGRESS', meta={'step': f'Processing {ext} not fully implemented yet'})
        return {"status": "skipped", "reason": "format_not_implemented"}

def process_docx(file_path, job_id, celery_task):
    celery_task.update_state(state='PROGRESS', meta={'step': 'Parsing Word Document...', 'progress': 20})
    
    try:
        doc = Document(file_path)
        
        # Determine output path
        base_name = os.path.splitext(file_path)[0]
        out_path = f"{base_name}_translated.docx"
        
        total_grafs = len(doc.paragraphs)
        
        celery_task.update_state(state='PROGRESS', meta={'step': 'Translating text blocks...', 'progress': 40})
        
        # Naive traversal - in real agent we'd use XML parsing for deep structure
        for i, para in enumerate(doc.paragraphs):
            if para.text.strip():
                # HERE: Call actual Translation API
                # For now, we just append "[TRANSLATED]" to prove layout preservation
                para.text = f"[TR] {para.text}"
            
            if i % 10 == 0:
                progress = 40 + int((i / total_grafs) * 40)
                celery_task.update_state(state='PROGRESS', meta={'step': 'Translating...', 'progress': progress})

        celery_task.update_state(state='PROGRESS', meta={'step': 'Saving document...', 'progress': 90})
        doc.save(out_path)
        
        return {
            "status": "completed",
            "type": "document",
            "output_file": os.path.basename(out_path)
        }
        
    except Exception as e:
        logger.error(f"Docx Error: {e}")
        raise e
