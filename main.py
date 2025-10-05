from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from pathlib import Path
import uuid, subprocess

app = FastAPI(title="Transcription Demo (Sprint 0)")

# Folders we use
DATA = Path("data")
UPLOADS = DATA / "uploads"
PROCESSED = DATA / "processed"
for p in (UPLOADS, PROCESSED):
    p.mkdir(parents=True, exist_ok=True)

def run_ffmpeg_to_wav(input_path: Path, out_path: Path):
    """
    Convert input audio/video to 16kHz mono WAV using ffmpeg.
    """
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-ac", "1", "-ar", "16000", str(out_path)]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(e.stderr.decode(errors="ignore"))

@app.get("/", include_in_schema=False)
def root():
    # redirect the bare domain to the docs so it never 404s
    return RedirectResponse(url="/docs")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    allowed = {"audio/mpeg","audio/mp3","audio/wav","video/mp4","audio/mp4","video/quicktime"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported content type: {file.content_type}")

    job_id = str(uuid.uuid4())[:8]
    ext = Path(file.filename).suffix or ".bin"
    in_path = UPLOADS / f"{job_id}{ext}"
    out_path = PROCESSED / f"{job_id}.wav"

    with in_path.open("wb") as f:
        f.write(await file.read())

    try:
        run_ffmpeg_to_wav(in_path, out_path)
    except RuntimeError as err:
        raise HTTPException(status_code=500, detail=f"FFmpeg failed: {err}")

    return {"job_id": job_id, "wav": str(out_path)}

@app.get("/download/wav/{job_id}")
def download_wav(job_id: str):
    fp = PROCESSED / f"{job_id}.wav"
    if not fp.exists():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(fp, media_type="audio/wav", filename=f"{job_id}.wav")
