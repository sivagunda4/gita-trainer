#!/usr/bin/env python3
"""
One-time offline preprocessing for Chapter 5 teacher audio.
Generates per-verse JSON answer keys containing MFCCs, z-score normalized
semitone F0 pitch contours, and (optionally) CTC Forced Alignment akṣara timestamps.

Usage:
    python preprocess_teacher.py --audio ../ch05/audio.mp3 --out ./answer_keys
    # Optional syllable-level CTC forced alignment (requires torch + torchaudio + transformers):
    python preprocess_teacher.py --audio ../ch05/audio.mp3 --out ./answer_keys --use-ctc
"""
import argparse
import json
import os
from pathlib import Path

import librosa
import numpy as np

SR = 16000
N_MFCC = 13


def extract_acoustic_features(y: np.ndarray, sr: int = SR):
    """Extract 13-dim MFCCs and z-score normalized semitone F0 contour."""
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=N_MFCC, n_fft=512, hop_length=160)
    # Remove C0 (overall loudness) for speaker/volume invariance
    mfcc_norm = (mfcc[1:] - np.mean(mfcc[1:], axis=1, keepdims=True)) / (
        np.std(mfcc[1:], axis=1, keepdims=True) + 1e-6
    )

    f0, voiced_flag, _ = librosa.pyin(
        y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=sr, hop_length=160
    )
    valid = ~np.isnan(f0) & (f0 > 0)
    f0_semitones = np.zeros_like(f0, dtype=np.float32)
    if np.any(valid):
        st = 12.0 * np.log2(f0[valid] / 110.0)
        mu, sd = float(np.mean(st)), float(np.std(st) + 1e-6)
        f0_semitones[valid] = (st - mu) / sd

    return {
        "sr": sr,
        "hop_length": 160,
        "duration": round(float(len(y)) / sr, 3),
        "mfcc": np.round(mfcc_norm.T, 4).tolist(),
        "f0_z_semitones": np.round(f0_semitones, 4).tolist(),
        "voiced": [bool(v) for v in voiced_flag],
    }


def optional_ctc_align(y: np.ndarray, text: str, sr: int = SR):
    """
    Hook for Sanskrit CTC Forced Alignment using torchaudio.functional.forced_align.
    Compatible with Hugging Face Sanskrit Wav2Vec2 models (e.g. Vakyansh / Su-śrotā).
    """
    try:
        import torch
        import torchaudio
        from transformers import AutoProcessor, AutoModelForCTC
    except ImportError as exc:
        raise RuntimeError(
            "Install torch, torchaudio, and transformers to enable --use-ctc"
        ) from exc

    model_id = os.environ.get("SANSKRIT_CTC_MODEL", "ai4bharat/indicwav2vec_v1_sanskrit")
    processor = AutoProcessor.from_pretrained(model_id)
    model = AutoModelForCTC.from_pretrained(model_id).eval()

    inputs = processor(y, sampling_rate=sr, return_tensors="pt", padding=True)
    with torch.inference_mode():
        logits = model(inputs.input_values).logits
        log_probs = torch.nn.functional.log_softmax(logits, dim=-1)

    vocab = processor.tokenizer.get_vocab()
    tokens = [vocab[ch] for ch in text if ch in vocab]
    if not tokens:
        return []
    targets = torch.tensor([tokens], dtype=torch.int32)
    aligned, scores = torchaudio.functional.forced_align(
        log_probs, targets, blank=processor.tokenizer.pad_token_id or 0
    )
    frame_sec = len(y) / sr / log_probs.shape[1]
    spans = torchaudio.functional.merge_tokens(aligned[0], scores[0].exp())
    chars = [ch for ch in text if ch in vocab]
    return [
        {
            "token": chars[i] if i < len(chars) else "",
            "start": round(sp.start * frame_sec, 3),
            "end": round(sp.end * frame_sec, 3),
            "gop": round(float(sp.score), 4),
        }
        for i, sp in enumerate(spans)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True, help="Path to ch05/audio.mp3")
    parser.add_argument("--meta", default="./ch05_verses.json", help="Verse text + timestamp JSON")
    parser.add_argument("--out", default="./answer_keys", help="Output folder for JSON answer keys")
    parser.add_argument("--use-ctc", action="store_true", help="Enable torchaudio CTC forced alignment")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    verses = json.loads(Path(args.meta).read_text(encoding="utf-8"))
    y_full, _ = librosa.load(args.audio, sr=SR, mono=True)

    for v in verses:
        s_idx = int(v["start"] * SR)
        e_idx = int(v["end"] * SR)
        y = y_full[s_idx:e_idx]
        feats = extract_acoustic_features(y, SR)
        key = {
            "chapter": 5,
            "verse_id": v["id"],
            "label": v["label"],
            "text_iast": v.get("text_iast", ""),
            "text_te": v.get("text_te", ""),
            "padas": v.get("padas", []),
            "features": feats,
        }
        if args.use_ctc and v.get("text_iast"):
            key["syllables"] = optional_ctc_align(y, v["text_iast"], SR)
        out_path = out_dir / f"ch05_{v['id']}.json"
        out_path.write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
        print(f"Saved {out_path} ({feats['duration']}s, {len(feats['mfcc'])} frames)")


if __name__ == "__main__":
    main()
