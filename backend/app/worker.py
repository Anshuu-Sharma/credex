import os
from celery import Celery
from app.config import settings

# Initialize Celery
celery_app = Celery(
    "credex_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

@celery_app.task(name="extract_document_task")
def extract_document_task(file_path: str, doc_type: str, custom_schema: dict = None):
    """
    Celery task to handle heavy OCR parsing (GOT-OCR2_0 / Table Transformer) asynchronously.
    """
    import asyncio
    from app.services.extractor import extract_document_data
    
    # Run the async extractor inside the synchronous Celery task
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    result = loop.run_until_complete(extract_document_data(file_path, doc_type, custom_schema))
    return result
