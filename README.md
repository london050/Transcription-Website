# Transcription Website — Sprint 0

Uploads audio/video → converts to 16kHz mono WAV using FFmpeg.
This proves our environment + integration (FastAPI + FFmpeg).

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate        # mac/linux
# .venv\Scripts\activate         # windows (later)

pip install -r requirements.txt
uvicorn main:app --reload