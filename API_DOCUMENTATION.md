# Subtitle Generator API Documentation

This document provides comprehensive information about the Subtitle Generator API endpoints, request/response formats, and usage examples.

## Base URL

```
http://localhost:8000  # Development
https://your-domain.com  # Production
```

## Authentication

Currently, the API does not require authentication. For production deployments, consider implementing API key authentication or OAuth2.

## Content Types

- **Request**: `multipart/form-data` for file uploads, `application/json` for other requests
- **Response**: `application/json`

## Error Handling

All API endpoints return consistent error responses:

```json
{
    "error": "Error message description",
    "details": {
        "field": "Additional error details"
    }
}
```

HTTP Status Codes:
- `200`: Success
- `400`: Bad Request (validation errors)
- `404`: Not Found
- `500`: Internal Server Error

## Endpoints

### 1. Upload Media File

Upload an audio or video file for processing.

**Endpoint**: `POST /api/upload/`

**Request**:
```bash
curl -X POST http://localhost:8000/api/upload/ \
  -F "file=@path/to/your/audio.mp3"
```

**Response**:
```json
{
    "success": true,
    "file_id": "uuid-string",
    "filename": "audio.mp3",
    "status": "uploaded",
    "message": "File uploaded successfully"
}
```

**Supported Formats**:
- Video: MP4, MKV, AVI, MOV, WebM
- Audio: MP3, WAV, FLAC, M4A, OGG

**File Size Limit**: 100MB

### 2. Check File Status

Get the current processing status of an uploaded file.

**Endpoint**: `GET /api/status/{file_id}/`

**Request**:
```bash
curl http://localhost:8000/api/status/your-file-id/
```

**Response**:
```json
{
    "file_id": "uuid-string",
    "filename": "audio.mp3",
    "status": "completed",
    "uploaded_at": "2024-01-01T12:00:00Z",
    "detected_language": "en",
    "language_confidence": 0.95,
    "duration": 120.5,
    "task_status": {
        "status": "completed",
        "started_at": "2024-01-01T12:01:00Z",
        "completed_at": "2024-01-01T12:05:00Z"
    },
    "transcriptions": [
        {
            "id": "transcription-uuid",
            "status": "completed",
            "model": "large-v3",
            "created_at": "2024-01-01T12:01:00Z",
            "completed_at": "2024-01-01T12:05:00Z",
            "processing_time": 240.0,
            "subtitles": [
                {
                    "id": "subtitle-uuid",
                    "language": "en",
                    "format": "srt",
                    "is_translation": false,
                    "file_size": 1024
                }
            ]
        }
    ]
}
```

**Status Values**:
- `uploaded`: File uploaded, ready for processing
- `processing`: Currently being transcribed
- `completed`: Processing finished successfully
- `failed`: Processing failed

### 3. Start Transcription

Begin transcription process for an uploaded file.

**Endpoint**: `POST /api/transcribe/{file_id}/`

**Request**:
```bash
curl -X POST http://localhost:8000/api/transcribe/your-file-id/ \
  -H "Content-Type: application/json" \
  -d '{
    "model": "large-v3"
  }'
```

**Parameters**:
- `model` (optional): Whisper model to use. Options: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3`. Default: `large-v3`

**Response**:
```json
{
    "success": true,
    "file_id": "uuid-string",
    "status": "processing",
    "model": "large-v3",
    "message": "Transcription task started successfully"
}
```

### 4. Generate Translations

Create translated subtitle files for a completed transcription.

**Endpoint**: `POST /api/translate/{transcription_id}/`

**Request**:
```bash
curl -X POST http://localhost:8000/api/translate/your-transcription-id/ \
  -H "Content-Type: application/json" \
  -d '{
    "languages": ["en", "pa", "zh"]
  }'
```

**Parameters**:
- `languages` (optional): Array of target language codes. Default: `["en", "pa", "zh"]`

**Language Codes**:
- `en`: English
- `pa`: Punjabi (ਪੰਜਾਬੀ)
- `zh`: Chinese (中文)

**Response**:
```json
{
    "success": true,
    "transcription_id": "uuid-string",
    "target_languages": ["en", "pa", "zh"],
    "generated_subtitles": [
        {
            "id": "subtitle-uuid",
            "language": "en",
            "language_name": "English",
            "format": "srt",
            "file_size": 2048,
            "is_translation": true,
            "confidence": 0.87
        }
    ],
    "message": "Successfully generated 3 translated subtitle files"
}
```

### 5. Download Files

Download generated files using the web interface or direct links.

#### Download Transcript
**Endpoint**: `GET /download/transcript/{transcription_id}/`

#### Download Subtitle
**Endpoint**: `GET /download/subtitle/{subtitle_id}/`

#### Download All Files (ZIP)
**Endpoint**: `GET /download/all/{transcription_id}/`

**Example**:
```bash
# Download transcript
curl -O http://localhost:8000/download/transcript/your-transcription-id/

# Download subtitle
curl -O http://localhost:8000/download/subtitle/your-subtitle-id/

# Download all files as ZIP
curl -O http://localhost:8000/download/all/your-transcription-id/
```

## Usage Examples

### Complete Workflow Example

```bash
#!/bin/bash

# 1. Upload file
UPLOAD_RESPONSE=$(curl -s -X POST http://localhost:8000/api/upload/ \
  -F "file=@sample_audio.mp3")

FILE_ID=$(echo $UPLOAD_RESPONSE | jq -r '.file_id')
echo "File uploaded: $FILE_ID"

# 2. Start transcription
curl -s -X POST http://localhost:8000/api/transcribe/$FILE_ID/ \
  -H "Content-Type: application/json" \
  -d '{"model": "large-v3"}'

echo "Transcription started"

# 3. Check status (poll until completed)
while true; do
    STATUS_RESPONSE=$(curl -s http://localhost:8000/api/status/$FILE_ID/)
    STATUS=$(echo $STATUS_RESPONSE | jq -r '.status')
    
    echo "Current status: $STATUS"
    
    if [ "$STATUS" = "completed" ]; then
        break
    elif [ "$STATUS" = "failed" ]; then
        echo "Processing failed"
        exit 1
    fi
    
    sleep 10
done

# 4. Get transcription ID
TRANSCRIPTION_ID=$(echo $STATUS_RESPONSE | jq -r '.transcriptions[0].id')

# 5. Generate translations
curl -s -X POST http://localhost:8000/api/translate/$TRANSCRIPTION_ID/ \
  -H "Content-Type: application/json" \
  -d '{"languages": ["en", "pa", "zh"]}'

echo "Translations generated"

# 6. Download all files
curl -O http://localhost:8000/download/all/$TRANSCRIPTION_ID/

echo "Files downloaded"
```

### Python Example

```python
import requests
import time
import json

# Configuration
BASE_URL = "http://localhost:8000"
AUDIO_FILE = "sample_audio.mp3"

# Upload file
with open(AUDIO_FILE, 'rb') as f:
    response = requests.post(f"{BASE_URL}/api/upload/", files={'file': f})
    upload_data = response.json()
    file_id = upload_data['file_id']
    print(f"File uploaded: {file_id}")

# Start transcription
transcribe_response = requests.post(
    f"{BASE_URL}/api/transcribe/{file_id}/",
    json={"model": "large-v3"}
)
print("Transcription started")

# Poll for completion
while True:
    status_response = requests.get(f"{BASE_URL}/api/status/{file_id}/")
    status_data = status_response.json()
    
    if status_data['status'] == 'completed':
        transcription_id = status_data['transcriptions'][0]['id']
        break
    elif status_data['status'] == 'failed':
        print("Processing failed:", status_data.get('error'))
        exit(1)
    
    time.sleep(10)

# Generate translations
translate_response = requests.post(
    f"{BASE_URL}/api/translate/{transcription_id}/",
    json={"languages": ["en", "pa", "zh"]}
)
print("Translations generated")

# Download files
download_response = requests.get(f"{BASE_URL}/download/all/{transcription_id}/")
with open(f"subtitles_{file_id}.zip", 'wb') as f:
    f.write(download_response.content)
print("Files downloaded")
```

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider implementing rate limiting based on:
- IP address
- API key
- User account

## WebSocket Support

For real-time status updates, consider implementing WebSocket connections to receive live processing updates instead of polling the status endpoint.

## Webhook Support

Future versions may include webhook support to notify external systems when processing is complete:

```json
{
    "event": "transcription_completed",
    "file_id": "uuid-string",
    "transcription_id": "uuid-string",
    "status": "completed",
    "timestamp": "2024-01-01T12:05:00Z"
}
```

## Error Codes

| Code | Description |
|------|-------------|
| `FILE_TOO_LARGE` | File exceeds 100MB limit |
| `UNSUPPORTED_FORMAT` | File format not supported |
| `TRANSCRIPTION_FAILED` | Whisper processing failed |
| `TRANSLATION_FAILED` | Translation service error |
| `INVALID_FILE_ID` | File ID not found |
| `PROCESSING_IN_PROGRESS` | Cannot start new process while another is running |

## Support

For API support and questions:
1. Check the main README.md for setup instructions
2. Review error messages and status codes
3. Open an issue on GitHub for bugs or feature requests

---

**API Version**: 1.0  
**Last Updated**: January 2024

