from django import forms
from .models import SubtitleJob


class SubtitleJobForm(forms.ModelForm):
    """Form for creating subtitle jobs"""
    
    class Meta:
        model = SubtitleJob
        fields = ['file', 'source_language', 'target_languages']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.mp4,.mp3,.wav,.mkv,.avi,.mov,.flac,.m4a,.webm,.ogg'
            }),
            'source_language': forms.Select(attrs={'class': 'form-select'}),
            'target_languages': forms.CheckboxSelectMultiple(),
        }
    
    def clean_file(self):
        """Validate uploaded file"""
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (100MB limit)
            if file.size > 100 * 1024 * 1024:
                raise forms.ValidationError('File too large. Maximum size is 100MB.')
            
            # Check file extension
            allowed_extensions = ['mp4', 'mp3', 'wav', 'mkv', 'avi', 'mov', 'flac', 'm4a', 'webm', 'ogg']
            file_extension = file.name.lower().split('.')[-1]
            if file_extension not in allowed_extensions:
                raise forms.ValidationError(f'Unsupported file format. Allowed: {", ".join(allowed_extensions)}')
        
        return file
