from celery import Celery
import os
import time

# Configure Celery to use Redis
redis_url = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "srnarc_worker",
    broker=redis_url,
    backend=redis_url
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(bind=True)
def process_file(self, file_path: str, agent_type: str, job_id: str):
    """
    The Main Dispatcher Worker.
    Routes to specialized sub-functions based on agent_type.
    """
    self.update_state(state='STARTED', meta={'step': 'Identifying file type...', 'progress': 0})
    print(f"[Job {job_id}] Processing {file_path} as {agent_type}")
    
    # Import here to avoid circular dependencies if any
    from backend.tasks.document import process_document_task
    from backend.tasks.media import process_media_task
    from backend.tasks.image import process_image_task
    from backend.tasks.code import process_code_task
    
    try:
        if agent_type == "document":
            return process_document_task(file_path, job_id, self)
        elif agent_type == "multimedia":
            return process_media_task(file_path, job_id, self)
        elif agent_type == "image":
            return process_image_task(file_path, job_id, self)
        elif agent_type == "code":
            return process_code_task(file_path, job_id, self)
        else:
            return {"error": "Unknown agent type"}
            
    except Exception as e:
        self.update_state(state='FAILURE', meta={'error': str(e)})
        raise e
