# Voxora Piper TTS Server

A small open-source text-to-speech server built with FastAPI and Piper TTS.
It lets creators run local/server voices without per-generation API fees.

## Features
- `GET /health` — server status
- `GET /api/voices` — list configured voices
- `POST /api/tts` — generate downloadable WAV audio
- Speed control, character limit and simple rate limiting
- Docker support

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Download a Piper voice model into models/ (models are not included in this repo)
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Example request:
```bash
curl -X POST http://localhost:8000/api/tts \
  -H 'Content-Type: application/json' \
  -d '{"text":"Hello from Voxora","voice_id":"ruslan-ru","speed":1.0}' \
  --output speech.wav
```

## Voice models
Voice model files are not distributed here. Download models from the Piper voices project and check each model licence before commercial use.

## Why this exists
Voxora is being built as a public AI voice studio for creators who need affordable dubbing and voiceover tools, especially for documentary and short-form video work in languages such as Russian, Urdu, Hindi and English.

## License
MIT for the code in this repository. Voice models keep their own licences.
