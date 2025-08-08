from django.db import models
from django.core.validators import FileExtensionValidator
import uuid
import os


def upload_to(instance, filename):
    """Generate upload path for files"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('uploads', filename)


class SubtitleJob(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    LANGUAGE_CHOICES = [
        ('auto', 'Auto Detect'),
        ('en', 'English'),
        ('es', 'Spanish'),
        ('fr', 'French'),
        ('de', 'German'),
        ('it', 'Italian'),
        ('pt', 'Portuguese'),
        ('ru', 'Russian'),
        ('ja', 'Japanese'),
        ('ko', 'Korean'),
        ('zh', 'Chinese'),
        ('hi', 'Hindi'),
        ('ar', 'Arabic'),
        ('pa', 'Punjabi'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.FileField(
        upload_to=upload_to,
        validators=[FileExtensionValidator(
            allowed_extensions=['mp4', 'mp3', 'wav', 'mkv', 'avi', 'mov', 'flac', 'm4a', 'webm', 'ogg']
        )]
    )
    original_filename = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    source_language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='auto')
    target_languages = models.JSONField(default=list)  # List of target languages for translation
    
    # Results
    transcript = models.TextField(blank=True, null=True)
    english_subtitles = models.TextField(blank=True, null=True)
    punjabi_subtitles = models.TextField(blank=True, null=True)
    chinese_subtitles = models.TextField(blank=True, null=True)
    
    # File paths for generated subtitle files
    english_srt_file = models.CharField(max_length=500, blank=True, null=True)
    punjabi_srt_file = models.CharField(max_length=500, blank=True, null=True)
    chinese_srt_file = models.CharField(max_length=500, blank=True, null=True)
    
    # Metadata
    duration = models.FloatField(null=True, blank=True)  # Duration in seconds
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"SubtitleJob {self.id} - {self.original_filename}"
    
    @property
    def progress_percentage(self):
        """Calculate progress percentage based on status"""
        if self.status == 'pending':
            return 0
        elif self.status == 'processing':
            return 50
        elif self.status == 'completed':
            return 100
        elif self.status == 'failed':
            return 0
        return 0