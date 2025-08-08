import os
import uuid
import whisper
import ffmpeg
import torch
from pathlib import Path
from django.conf import settings
from django.core.files.storage import default_storage
from .models import SubtitleJob
import logging

# Try to import faster-whisper for better performance
try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False

logger = logging.getLogger(__name__)


class SubtitleService:
    """Service for processing subtitle generation with GPU optimization"""
    
    def __init__(self):
        self.model = None
        self.device = self._detect_device()
        self.model_size = self._select_optimal_model()
        self.fallback_models = getattr(settings, 'WHISPER_FALLBACK_MODELS', ['medium', 'base'])
        self.use_faster_whisper = FASTER_WHISPER_AVAILABLE
        
        logger.info(f"Initialized SubtitleService with device: {self.device}, model: {self.model_size}, faster-whisper: {self.use_faster_whisper}")
    
    def _detect_device(self):
        """Detect the best available device (GPU or CPU)"""
        if torch.cuda.is_available():
            device = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
            logger.info(f"GPU detected: {gpu_name}")
            return device
        else:
            logger.info("No GPU detected, using CPU")
            return "cpu"
    
    def _select_optimal_model(self):
        """Select optimal model based on available hardware"""
        base_model = getattr(settings, 'WHISPER_MODEL_SIZE', 'large')
        
        if self.device == "cuda":
            # GPU available - use largest model for best accuracy
            if base_model == 'large':
                return 'large-v3'  # Use latest large model for best accuracy
            return base_model
        else:
            # CPU only - use smaller model for reasonable performance
            if base_model in ['large', 'large-v3', 'large-v2', 'large-v1']:
                logger.warning(f"GPU not available, downgrading from {base_model} to medium for better CPU performance")
                return 'medium'
            return base_model
    
    def load_whisper_model(self):
        """Load Whisper model with GPU optimization"""
        if self.model is None:
            try:
                if self.use_faster_whisper:
                    logger.info(f"Loading faster-whisper {self.model_size} model on {self.device}...")
                    
                    # Configure device settings for faster-whisper
                    if self.device == "cuda":
                        self.model = WhisperModel(
                            self.model_size, 
                            device="cuda", 
                            compute_type="float16",  # Use float16 for GPU efficiency
                            download_root=None
                        )
                    else:
                        self.model = WhisperModel(
                            self.model_size, 
                            device="cpu", 
                            compute_type="int8",  # Use int8 for CPU efficiency
                            download_root=None
                        )
                    logger.info(f"Successfully loaded faster-whisper {self.model_size} model on {self.device}")
                else:
                    logger.info(f"Loading standard whisper {self.model_size} model...")
                    self.model = whisper.load_model(self.model_size, device=self.device)
                    logger.info(f"Successfully loaded standard whisper {self.model_size} model on {self.device}")
                    
            except Exception as e:
                logger.error(f"Failed to load Whisper {self.model_size} model: {e}")
                # Try to fall back to smaller models
                for fallback_model in self.fallback_models:
                    logger.info(f"Attempting to load {fallback_model} model as fallback...")
                    try:
                        if self.use_faster_whisper:
                            if self.device == "cuda":
                                self.model = WhisperModel(fallback_model, device="cuda", compute_type="float16")
                            else:
                                self.model = WhisperModel(fallback_model, device="cpu", compute_type="int8")
                        else:
                            self.model = whisper.load_model(fallback_model, device=self.device)
                        
                        self.model_size = fallback_model
                        logger.info(f"Successfully loaded {fallback_model} model as fallback on {self.device}")
                        break
                    except Exception as fallback_error:
                        logger.error(f"Failed to load {fallback_model} model: {fallback_error}")
                        continue
                
                if self.model is None:
                    logger.error("All Whisper model loading attempts failed")
                    raise Exception("Could not load any Whisper model")
    
    def process_subtitle_job(self, job_id):
        """Process a subtitle job"""
        try:
            job = SubtitleJob.objects.get(id=job_id)
            job.status = 'processing'
            job.save()
            
            # Load model
            self.load_whisper_model()
            logger.info(f"Using Whisper {self.model_size} model for transcription")
            
            # Get file path
            file_path = job.file.path
            
            # Extract audio if needed (for video files)
            audio_path = self.extract_audio(file_path)
            
            # Transcribe with optimized settings
            logger.info(f"Starting transcription for job {job_id} using {self.model_size} model on {self.device}")
            
            if self.use_faster_whisper:
                # Use faster-whisper for better performance and accuracy
                segments, info = self.model.transcribe(
                    audio_path,
                    beam_size=5,  # Higher beam size for better accuracy
                    language=None,  # Auto-detect language
                    temperature=0.0,  # Deterministic output for consistency
                    compression_ratio_threshold=2.4,
                    log_prob_threshold=-1.0,
                    no_speech_threshold=0.6,
                    condition_on_previous_text=True,
                    word_timestamps=True,  # Enable word-level timestamps
                    vad_filter=True,  # Voice activity detection
                    vad_parameters=dict(min_silence_duration_ms=500)
                )
                
                # Convert segments to the format expected by the rest of the code
                segments_list = []
                full_text = ""
                for segment in segments:
                    segments_list.append({
                        'start': segment.start,
                        'end': segment.end,
                        'text': segment.text
                    })
                    full_text += segment.text + " "
                
                result = {
                    "text": full_text.strip(),
                    "segments": segments_list,
                    "language": info.language,
                    "language_probability": info.language_probability
                }
                
                logger.info(f"Detected language: {info.language} (confidence: {info.language_probability:.2f})")
            else:
                # Use standard whisper
                result = self.model.transcribe(
                    audio_path,
                    language=None,  # Auto-detect language
                    temperature=0.0,  # Deterministic output
                    beam_size=5,  # Higher beam size for accuracy
                    best_of=5,  # Try multiple decodings
                    word_timestamps=True
                )
            
            # Save transcript
            job.transcript = result["text"]
            
            # Generate subtitle files
            srt_content = self.generate_srt(result["segments"])
            
            # For now, we'll use the same content for all languages
            # In a real implementation, you would use translation services
            job.english_subtitles = srt_content
            job.punjabi_subtitles = srt_content  # Placeholder
            job.chinese_subtitles = srt_content  # Placeholder
            
            # Save subtitle files
            self.save_subtitle_files(job, srt_content)
            
            job.status = 'completed'
            job.save()
            
            # Cleanup temporary audio file
            if audio_path != file_path:
                os.remove(audio_path)
                
            logger.info(f"Successfully processed job {job_id}")
            
        except Exception as e:
            logger.error(f"Error processing job {job_id}: {e}")
            job = SubtitleJob.objects.get(id=job_id)
            job.status = 'failed'
            job.error_message = str(e)
            job.save()
    
    def extract_audio(self, input_path):
        """Extract audio from video file if needed"""
        file_ext = Path(input_path).suffix.lower()
        
        # If it's already an audio file, return as is
        if file_ext in ['.mp3', '.wav', '.flac', '.m4a', '.ogg']:
            return input_path
        
        # Extract audio from video
        audio_path = input_path.replace(file_ext, '_audio.wav')
        
        try:
            (
                ffmpeg
                .input(input_path)
                .output(audio_path, acodec='pcm_s16le', ac=1, ar='16000')
                .overwrite_output()
                .run(quiet=True)
            )
            return audio_path
        except Exception as e:
            logger.error(f"Failed to extract audio: {e}")
            # Return original file if extraction fails
            return input_path
    
    def generate_srt(self, segments):
        """Generate SRT subtitle format from Whisper segments"""
        srt_content = ""
        
        for i, segment in enumerate(segments, 1):
            start_time = self.format_timestamp(segment['start'])
            end_time = self.format_timestamp(segment['end'])
            text = segment['text'].strip()
            
            srt_content += f"{i}\n"
            srt_content += f"{start_time} --> {end_time}\n"
            srt_content += f"{text}\n\n"
        
        return srt_content
    
    def format_timestamp(self, seconds):
        """Format timestamp for SRT format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = seconds % 60
        milliseconds = int((seconds % 1) * 1000)
        seconds = int(seconds)
        
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"
    
    def save_subtitle_files(self, job, srt_content):
        """Save subtitle files to media directory"""
        media_path = Path(settings.MEDIA_ROOT) / 'subtitles'
        media_path.mkdir(exist_ok=True)
        
        base_filename = f"{job.id}_{job.original_filename}"
        
        # Save English subtitles
        english_file = media_path / f"{base_filename}_english.srt"
        with open(english_file, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        job.english_srt_file = str(english_file.relative_to(settings.MEDIA_ROOT))
        
        # For now, save the same content for other languages
        punjabi_file = media_path / f"{base_filename}_punjabi.srt"
        with open(punjabi_file, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        job.punjabi_srt_file = str(punjabi_file.relative_to(settings.MEDIA_ROOT))
        
        chinese_file = media_path / f"{base_filename}_chinese.srt"
        with open(chinese_file, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        job.chinese_srt_file = str(chinese_file.relative_to(settings.MEDIA_ROOT))
