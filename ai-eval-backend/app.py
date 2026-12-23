#!/usr/bin/env python3
"""
FastAPI backend for Reference-Based Bhagavad Gītā Chanting Evaluation.
Compares student 16kHz mono WAV against preprocessed Chapter 5 teacher answer keys
using Dynamic Time Warping (DTW) on MFCCs, Rhythm/Chandas duration ratios, and
z-score normalized semitone Pitch/Svara contours.

Run:
    uvicorn app:app --host 0.0.0.0 --port 8000 --reload
"""
import io
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

SR = 16000
ANSWER_DIR = Path("./answer_keys")

app = FastAPI(title="Gita Sloka AI Evaluator (Chapter 5)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock down to your GitHub Pages domain in production
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_student_features(wav_bytes: bytes):
    y, sr = sf.read(io.BytesIO(wav_bytes), dtype="float32")
    if y.ndim > 1:
        y = np.mean(y, axis=1)
    if sr != SR:
        y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    y, _ = librosa.effects.trim(y, top_db=28)
    if len(y) < SR * 0.4:
        raise HTTPException(status_code=400, detail="Recording too short or silent.")

    mfcc = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=13, n_fft=512, hop_length=160)
    mfcc_norm = (mfcc[1:] - np.mean(mfcc[1:], axis=1, keepdims=True)) / (
        np.std(mfcc[1:], axis=1, keepdims=True) + 1e-6
    )

    f0, voiced_flag, _ = librosa.pyin(
        y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=SR, hop_length=160
    )
    valid = ~np.isnan(f0) & (f0 > 0)
    f0_st = np.zeros_like(f0, dtype=np.float32)
    if np.any(valid):
        st = 12.0 * np.log2(f0[valid] / 110.0)
        f0_st[valid] = (st - float(np.mean(st))) / float(np.std(st) + 1e-6)

    return mfcc_norm, f0_st, voiced_flag, float(len(y)) / SR


def score_from_distance(dist: float, scale: float = 4.5) -> int:
    return int(max(0, min(100, round(100.0 * np.exp(-dist / scale)))))


@app.get("/health")
def health():
    keys = sorted(p.name for p in ANSWER_DIR.glob("ch05_*.json")) if ANSWER_DIR.exists() else []
    return {"status": "ok", "loaded_verses": len(keys)}


@app.post("/evaluate")
async def evaluate(
    audio: UploadFile = File(...),
    verse_id: str = Form(...),
    chapter: int = Form(5),
):
    key_path = ANSWER_DIR / f"ch{chapter:02d}_{verse_id}.json"
    if not key_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Answer key {key_path.name} not found. Run preprocess_teacher.py first.",
        )

    ref = json.loads(key_path.read_text(encoding="utf-8"))
    t_mfcc = np.array(ref["features"]["mfcc"], dtype=np.float32).T
    t_f0 = np.array(ref["features"]["f0_z_semitones"], dtype=np.float32)
    t_voiced = np.array(ref["features"]["voiced"], dtype=bool)
    t_dur = float(ref["features"]["duration"])

    wav_bytes = await audio.read()
    s_mfcc, s_f0, s_voiced, s_dur = extract_student_features(wav_bytes)

    # DTW alignment on normalized MFCCs
    D, wp = librosa.sequence.dtw(X=s_mfcc, Y=t_mfcc, metric="euclidean")
    path = wp[::-1]  # forward in time: (student_frame, teacher_frame)
    mean_dtw = float(D[s_mfcc.shape[1] - 1, t_mfcc.shape[1] - 1] / len(path))
    pronunciation_score = score_from_distance(mean_dtw, scale=5.0)

    # Segment-level breakdown across 4 quarters (or CTC syllables when available)
    segments = []
    n_t = t_mfcc.shape[1]
    n_s = s_mfcc.shape[1]
    padas = ref.get("padas") or []
    for q_idx in range(4):
        t0 = int(q_idx * n_t / 4)
        t1 = int((q_idx + 1) * n_t / 4) - 1
        pts = [(sf_i, tf_i) for (sf_i, tf_i) in path if t0 <= tf_i <= t1]
        if not pts:
            continue
        s_frames = [p[0] for p in pts]
        s0, s1 = min(s_frames), max(s_frames)
        # MFCC DTW distance for this quarter
        local_dists = [float(np.linalg.norm(s_mfcc[:, si] - t_mfcc[:, ti])) for si, ti in pts]
        q_pron = score_from_distance(float(np.mean(local_dists)), scale=5.0)

        # Rhythm / Chandas ratio
        t_ratio = (t1 - t0 + 1) / max(1, n_t)
        s_ratio = (s1 - s0 + 1) / max(1, n_s)
        ratio_diff = abs(s_ratio - t_ratio)
        q_rhythm = int(max(0, min(100, round(100.0 * (1.0 - ratio_diff * 4.5)))))
        rhythm_note = "On pace" if ratio_diff < 0.045 else ("Rushed" if s_ratio < t_ratio else "Dragged")

        # Pitch / Svara similarity on mutually voiced frames
        f0_diffs = [
            abs(float(s_f0[si]) - float(t_f0[ti]))
            for si, ti in pts
            if si < len(s_f0) and ti < len(t_f0) and s_voiced[si] and t_voiced[ti]
        ]
        q_svara = score_from_distance(float(np.mean(f0_diffs)) if f0_diffs else 1.2, scale=2.2)

        q_overall = int(round(0.45 * q_pron + 0.30 * q_rhythm + 0.25 * q_svara))
        status = "good" if q_overall >= 75 else ("warn" if q_overall >= 55 else "bad")

        segments.append({
            "index": q_idx + 1,
            "label": f"Q{q_idx + 1}",
            "text": padas[q_idx] if q_idx < len(padas) else "",
            "pronunciation": q_pron,
            "rhythm": q_rhythm,
            "rhythm_note": rhythm_note,
            "svara": q_svara,
            "overall": q_overall,
            "status": status,
            "student_start": round(s0 * 160 / SR, 3),
            "student_end": round((s1 + 1) * 160 / SR, 3),
            "teacher_start": round(t0 * 160 / SR, 3),
            "teacher_end": round((t1 + 1) * 160 / SR, 3),
        })

    rhythm_score = int(round(np.mean([s["rhythm"] for s in segments]))) if segments else 0
    svara_score = int(round(np.mean([s["svara"] for s in segments]))) if segments else 0
    overall = int(round(0.45 * pronunciation_score + 0.30 * rhythm_score + 0.25 * svara_score))

    return {
        "engine": "fastapi-dtw-mfcc-pyin",
        "verse_id": verse_id,
        "overall": overall,
        "pronunciation": pronunciation_score,
        "rhythm": rhythm_score,
        "svara": svara_score,
        "teacher_duration": round(t_dur, 2),
        "student_duration": round(s_dur, 2),
        "segments": segments,
        "pitch_teacher": [round(float(x), 3) for x in t_f0[::4]],
        "pitch_student": [round(float(x), 3) for x in s_f0[::4]],
    }
