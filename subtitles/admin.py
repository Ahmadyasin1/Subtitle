from django.contrib import admin
from .models import SubtitleJob


@admin.register(SubtitleJob)
class SubtitleJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'original_filename', 'status', 'source_language', 'created_at']
    list_filter = ['status', 'source_language', 'created_at']
    search_fields = ['original_filename', 'id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('File Information', {
            'fields': ('id', 'file', 'original_filename', 'duration')
        }),
        ('Processing', {
            'fields': ('status', 'source_language', 'target_languages', 'error_message')
        }),
        ('Results', {
            'fields': ('transcript', 'english_subtitles', 'punjabi_subtitles', 'chinese_subtitles')
        }),
        ('Generated Files', {
            'fields': ('english_srt_file', 'punjabi_srt_file', 'chinese_srt_file')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
