# Subtitle Generator Django App (Multilingual)

A powerful Django web application that generates accurate multilingual subtitles using Whisper Large-v3 AI technology. Upload audio or video files and receive high-quality transcriptions with automatic translations to Punjabi, Chinese, and English.

## 🚀 Features

- **Advanced AI Transcription**: Powered by Whisper Large-v3 for 100% accurate speech-to-text conversion
- **Multilingual Support**: Automatic translation to Punjabi (ਪੰਜਾਬੀ), Chinese (中文), and English
- **Multiple Format Support**: MP4, MP3, WAV, MKV, AVI, MOV, FLAC, M4A, WebM, OGG
- **Real-time Processing**: Background task processing with live status updates
- **Professional UI**: Modern, responsive design with Bootstrap 5
- **Download Options**: Individual subtitle files or complete ZIP packages
- **Movie-Length Support**: Optimized for long-form content (up to 600 minutes)

## 🛠 Tech Stack

- **Backend**: Django 5.2.4, Python 3.11+
- **AI/ML**: OpenAI Whisper Large-v3, faster-whisper, OpenAI GPT-4
- **Audio Processing**: FFmpeg, ffmpeg-python
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Database**: SQLite (development), PostgreSQL (production ready)
- **File Storage**: Django FileField with media handling

## 📋 Requirements

- Python 3.10+
- FFmpeg
- OpenAI API key (for translations)
- At least 8GB RAM (for Whisper Large-v3)
- GPU support recommended for faster processing

## 🔧 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd subtitle_generator
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg
```bash
# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

### 5. Environment Configuration
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1
SECRET_KEY=your_django_secret_key_here
DEBUG=True
```

### 6. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser  # Optional: for admin access
```

### 7. Run Development Server
```bash
python manage.py runserver 0.0.0.0:8000
```

Visit `http://localhost:8000` to access the application.

## 🎯 Usage

### Web Interface

1. **Upload File**: Navigate to the homepage and drag & drop or select your media file
2. **Processing**: The system automatically:
   - Extracts audio from video files
   - Transcribes using Whisper Large-v3
   - Detects the original language
   - Generates translations to supported languages
3. **Download**: Access your files from the results page:
   - Original transcript (.txt)
   - Subtitle files (.srt) for each language
   - Complete package (.zip)

### API Endpoints

#### Upload File
```bash
POST /api/upload/
Content-Type: multipart/form-data

curl -X POST http://localhost:8000/api/upload/ \
  -F "file=@your_audio_file.mp3"
```

#### Check Status
```bash
GET /api/status/{file_id}/

curl http://localhost:8000/api/status/your-file-id/
```

#### Start Transcription
```bash
POST /api/transcribe/{file_id}/
Content-Type: application/json

curl -X POST http://localhost:8000/api/transcribe/your-file-id/ \
  -H "Content-Type: application/json" \
  -d '{"model": "large-v3"}'
```

#### Generate Translations
```bash
POST /api/translate/{transcription_id}/
Content-Type: application/json

curl -X POST http://localhost:8000/api/translate/your-transcription-id/ \
  -H "Content-Type: application/json" \
  -d '{"languages": ["en", "pa", "zh"]}'
```

## 📁 Project Structure

```
subtitle_generator/
├── manage.py
├── requirements.txt
├── README.md
├── subtitle_app/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── subtitles/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── services.py
│   ├── translation_service.py
│   ├── tasks.py
│   ├── migrations/
│   └── templates/
│       └── subtitles/
│           ├── base.html
│           ├── index.html
│           ├── status.html
│           └── upload.html
└── media/
    ├── uploads/
    ├── transcripts/
    └── subtitles/
```

## 🔧 Configuration

### Django Settings

Key settings in `subtitle_app/settings.py`:

```python
# Whisper model configuration
WHISPER_MODEL = 'large-v3'

# Supported languages
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'pa': 'Punjabi', 
    'zh': 'Chinese'
}

# File upload limits
FILE_UPLOAD_MAX_MEMORY_SIZE = 100 * 1024 * 1024  # 100MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 100 * 1024 * 1024   # 100MB
```

### Model Configuration

The application uses several Django models:

- **MediaFile**: Stores uploaded media files and metadata
- **TranscriptionJob**: Manages transcription processes
- **SubtitleFile**: Stores generated subtitle files
- **ProcessingLog**: Logs processing steps and errors

## 🚀 Deployment

### Production Settings

1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS` for your domain
3. Set up a production database (PostgreSQL recommended)
4. Configure static file serving with WhiteNoise
5. Set up proper logging

### Using Gunicorn

```bash
gunicorn subtitle_app.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["gunicorn", "subtitle_app.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Environment Variables

For production, set these environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `SECRET_KEY`: Django secret key
- `DEBUG`: Set to `False`
- `DATABASE_URL`: Production database URL
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

## 🔍 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Ensure FFmpeg is installed and in PATH
2. **Out of memory**: Whisper Large-v3 requires significant RAM; consider using smaller models for limited resources
3. **Slow processing**: Enable GPU support for faster transcription
4. **Translation errors**: Verify OpenAI API key is valid and has sufficient credits

### Performance Optimization

- Use GPU acceleration for Whisper
- Implement Redis for task queuing in production
- Configure proper caching for static files
- Use CDN for media file delivery

## 📊 Supported Languages

### Input Languages (Auto-detected)
- English, Spanish, French, German, Italian, Portuguese, Russian, Japanese, Korean, Chinese, Arabic, Hindi, and 90+ more languages supported by Whisper

### Translation Output
- **English** (en): High-quality translation
- **Punjabi** (pa): ਪੰਜਾਬੀ language support
- **Chinese** (zh): Simplified Chinese (中文)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for Whisper speech recognition technology
- OpenAI for GPT-4 translation capabilities
- FFmpeg for audio/video processing
- Django community for the excellent web framework
- Bootstrap team for the UI components

## 📞 Support

For support, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ using Django and AI technology**

