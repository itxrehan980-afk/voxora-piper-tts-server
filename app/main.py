import io, os, time, wave
from collections import defaultdict, deque
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent.parent
MODELS = BASE / "models"
MAX_CHARS = int(os.getenv("MAX_CHARS", "2000"))
RATE_LIMIT = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
hits = defaultdict(deque)

VOICES = {
    "ruslan-ru": {"name": "Ruslan — Russian Documentary", "language": "ru-RU", "engine": "piper", "model": "ru_RU-ruslan-medium.onnx", "real_server_voice": True},
}

app = FastAPI(title="Voxora Voice API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "https://voxora-voices.netlify.app").split(","), allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])

class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_CHARS)
    voice_id: str = "ruslan-ru"
    speed: float = Field(default=1.0, ge=0.6, le=1.4)

def rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = time.time(); q = hits[ip]
    while q and q[0] < now - 60: q.popleft()
    if len(q) >= RATE_LIMIT: raise HTTPException(429, "Too many requests. Please wait a minute.")
    q.append(now)

@app.get("/health")
def health():
    return {"ok": True, "service": "voxora-voice-api", "voices": list(VOICES)}

@app.get("/api/voices")
def voices():
    return {"voices": [{"id": k, **{x: v[x] for x in ("name", "language", "engine", "real_server_voice")}} for k, v in VOICES.items()]}

@app.post("/api/tts")
def tts(body: TTSRequest, request: Request):
    rate_limit(request)
    voice = VOICES.get(body.voice_id)
    if not voice: raise HTTPException(404, "Voice not found.")
    model = MODELS / voice["model"]
    if not model.exists(): raise HTTPException(503, "Voice model is not installed on this server.")
    try:
        from piper_tts import PiperVoice
        from piper_tts.config import SynthesisConfig
        piper_voice = PiperVoice.load(str(model))
        audio = io.BytesIO()
        with wave.open(audio, "wb") as wav_file:
            piper_voice.synthesize_wav(body.text.strip(), wav_file, syn_config=SynthesisConfig(length_scale=1.0 / body.speed))
    except Exception as exc:
        raise HTTPException(502, "Voice generation failed. Please retry.") from exc
    return Response(content=audio.getvalue(), media_type="audio/wav", headers={"Content-Disposition": "attachment; filename=voxora-voice.wav", "X-Voxora-Voice": body.voice_id, "X-Voxora-Characters": str(len(body.text))})

@app.post("/api/voice-design")
def voice_design():
    raise HTTPException(501, "Qwen VoiceDesign worker is not connected yet.")

@app.post("/api/voice-clone")
def voice_clone():
    raise HTTPException(501, "Qwen voice clone worker is not connected yet.")
