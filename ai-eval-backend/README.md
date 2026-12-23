# Chapter 5 AI Evaluation Backend (Optional FastAPI Server)

The frontend (`ch05/index.html` → **6. AI Evaluate**) already works **100% locally in the browser** on GitHub Pages using Web Audio MFCCs, Dynamic Time Warping (DTW), Rhythm/Chandas ratios, and z-score normalized semitone Pitch/Svara contours.

If you want to upgrade to server-side Python processing (with optional `torchaudio.functional.forced_align` using a Sanskrit CTC model like **Vakyansh Wav2Vec2** or **Su-śrotā**):

## Quick Start

```bash
cd ai-eval-backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. One-time offline preprocessing of Chapter 5 teacher recording
python preprocess_teacher.py --audio ../ch05/audio.mp3 --meta ./ch05_verses.json --out ./answer_keys
# (Add --use-ctc after installing torch, torchaudio, and transformers for akṣara-level alignment)

# 2. Start the FastAPI server
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Connect to the Web App

Open **Chapter 5 → 6. AI Evaluate → Advanced: FastAPI CTC Backend**, paste `http://localhost:8000` (or your deployed Render / Hugging Face Spaces / Cloud Run URL), and click **Evaluate**.
