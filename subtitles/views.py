from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse, Http404
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.conf import settings
import json
import os
import threading
from .models import SubtitleJob
from .services import SubtitleService


def home(request):
    """Home page with upload form"""
    recent_jobs = SubtitleJob.objects.all()[:5]
    return render(request, 'subtitles/home.html', {
        'recent_jobs': recent_jobs
    })


@csrf_exempt
@require_http_methods(["POST"])
def upload_file(request):
    """Handle file upload and start processing"""
    try:
        if 'file' not in request.FILES:
            return JsonResponse({'error': 'No file provided'}, status=400)
        
        file = request.FILES['file']
        
        # Validate file size (100MB limit)
        if file.size > 100 * 1024 * 1024:
            return JsonResponse({'error': 'File too large. Maximum size is 100MB.'}, status=400)
        
        # Validate file extension
        allowed_extensions = ['mp4', 'mp3', 'wav', 'mkv', 'avi', 'mov', 'flac', 'm4a', 'webm', 'ogg']
        file_extension = file.name.lower().split('.')[-1]
        if file_extension not in allowed_extensions:
            return JsonResponse({'error': f'Unsupported file format. Allowed: {", ".join(allowed_extensions)}'}, status=400)
        
        source_language = request.POST.get('source_language', 'auto')
        target_languages = request.POST.getlist('target_languages')
        
        if not target_languages:
            target_languages = ['en', 'pa', 'zh']  # Default languages
        
        # Create job record
        job = SubtitleJob.objects.create(
            file=file,
            original_filename=file.name,
            source_language=source_language,
            target_languages=target_languages,
            status='pending'
        )
        
        # Start processing in background thread
        def process_job():
            try:
                service = SubtitleService()
                service.process_subtitle_job(job.id)
            except Exception as e:
                # Update job status on error
                job_obj = SubtitleJob.objects.get(id=job.id)
                job_obj.status = 'failed'
                job_obj.error_message = str(e)
                job_obj.save()
        
        thread = threading.Thread(target=process_job)
        thread.daemon = True
        thread.start()
        
        return JsonResponse({
            'job_id': str(job.id),
            'status': 'success',
            'message': 'File uploaded successfully. Processing started.'
        })
    
    except Exception as e:
        return JsonResponse({'error': f'Upload failed: {str(e)}'}, status=500)


def job_detail(request, job_id):
    """Job detail page"""
    job = get_object_or_404(SubtitleJob, id=job_id)
    return render(request, 'subtitles/job_detail.html', {
        'job': job
    })


def job_status(request, job_id):
    """Get job status via AJAX"""
    job = get_object_or_404(SubtitleJob, id=job_id)
    
    data = {
        'status': job.status,
        'progress': job.progress_percentage,
        'error_message': job.error_message,
    }
    
    if job.status == 'completed':
        data.update({
            'transcript': job.transcript,
            'english_subtitles': job.english_subtitles,
            'punjabi_subtitles': job.punjabi_subtitles,
            'chinese_subtitles': job.chinese_subtitles,
            'download_links': {
                'english': f'/download/{job_id}/english/',
                'punjabi': f'/download/{job_id}/punjabi/',
                'chinese': f'/download/{job_id}/chinese/',
            }
        })
    
    return JsonResponse(data)


def download_subtitle(request, job_id, language):
    """Download subtitle file"""
    job = get_object_or_404(SubtitleJob, id=job_id)
    
    if job.status != 'completed':
        raise Http404("Subtitles not ready")
    
    # Get the appropriate subtitle content
    if language == 'english':
        content = job.english_subtitles
        filename = f"{job.original_filename}_english.srt"
    elif language == 'punjabi':
        content = job.punjabi_subtitles
        filename = f"{job.original_filename}_punjabi.srt"
    elif language == 'chinese':
        content = job.chinese_subtitles
        filename = f"{job.original_filename}_chinese.srt"
    else:
        raise Http404("Invalid language")
    
    if not content:
        raise Http404("Subtitles not available for this language")
    
    response = HttpResponse(content, content_type='text/plain; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def job_list(request):
    """List all jobs"""
    jobs = SubtitleJob.objects.all()
    return render(request, 'subtitles/job_list.html', {
        'jobs': jobs
    })
