import os
import ffmpeg
import whisper
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

# Load model globally (optimization for worker)
# In production, might want to lazy load or use a dedicated model server
try:
    model = whisper.load_model("base") # using base for speed in dev, use "large" in prod
except Exception as e:
    logger.warning(f"Could not load Whisper model: {e}")
    model = None

def process_media_task(file_path: str, job_id: str, celery_task):
    """
    1. Extract Audio (if video) using FFMPEG
    2. Transcribe using Whisper
    3. Generate Subtitles (SRT/VTT)
    """
    logger.info(f"Setting up media processing for {file_path}")
    
    # 1. Output paths
    base_name = os.path.splitext(file_path)[0]
    audio_path = f"{base_name}.wav"
    srt_path = f"{base_name}.srt"
    
    # 2. Extract Audio
    celery_task.update_state(state='PROGRESS', meta={'step': 'Extracting audio track...', 'progress': 10})
    try:
        (
            ffmpeg
            .input(file_path)
            .output(audio_path, acodec='pcm_s16le', ac=1, ar='16k')
            .overwrite_output()
            .run(quiet=True)
        )
    except ffmpeg.Error as e:
        logger.error(f"FFMPEG Error: {e.stderr.decode('utf8')}")
        raise RuntimeError("FFMPEG failed processing")

    # 3. Transcribe
    celery_task.update_state(state='PROGRESS', meta={'step': 'Running Whisper AI...', 'progress': 30})
    if not model:
        raise RuntimeError("Whisper model not loaded")
    
    result = model.transcribe(audio_path)
    
    # 4. Write SRT
    celery_task.update_state(state='PROGRESS', meta={'step': 'Formatting subtitles...', 'progress': 80})
    save_as_srt(result["segments"], srt_path)
    
    # Cleanup intermediate audio
    if os.path.exists(audio_path):
        os.remove(audio_path)

    return {
        "status": "completed",
        "type": "media",
        "output_file": os.path.basename(srt_path),
        "transcript_preview": result["text"][:200]
    }

def save_as_srt(segments, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments):
            start = format_timestamp(segment['start'])
            end = format_timestamp(segment['end'])
            text = segment['text'].strip()
            
            f.write(f"{i + 1}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{text}\n\n")

def format_timestamp(seconds: float):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"
