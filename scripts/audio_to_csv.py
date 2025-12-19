#!/usr/bin/env python3
"""audio_to_csv.py — audio→features→per-frame CSV (0..1 channels)

Install:
  python3 -m pip install librosa soundfile numpy

Usage:
  python3 scripts/audio_to_csv.py input.wav -o out/controls.csv --fps 30 --preset boom
"""

from __future__ import annotations
import argparse, csv, math
from pathlib import Path
from typing import Dict, Tuple
import numpy as np
import librosa

def alpha_from_half_life(half_life_s: float, fps: float) -> float:
    if half_life_s <= 0:
        return 1.0
    return 1.0 - math.exp(-math.log(2.0) / (half_life_s * fps))

def exp_smooth(x: np.ndarray, alpha: float) -> np.ndarray:
    y = np.empty_like(x, dtype=float)
    y[0] = float(x[0]) if len(x) else 0.0
    for i in range(1, len(x)):
        y[i] = y[i - 1] + alpha * (float(x[i]) - y[i - 1])
    return y

def clamp_percentile_norm(x: np.ndarray, lo_p: float = 1.0, hi_p: float = 99.0) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return np.zeros_like(x)
    lo = np.percentile(x, lo_p)
    hi = np.percentile(x, hi_p)
    if hi <= lo:
        return np.zeros_like(x)
    y = np.clip(x, lo, hi)
    return (y - lo) / (hi - lo)

def power_curve(x01: np.ndarray, gamma: float) -> np.ndarray:
    x01 = np.clip(x01, 0.0, 1.0)
    return np.power(x01, gamma)

def band_energies_from_stft(
    y: np.ndarray, sr: int, hop_length: int, n_fft: int,
    low_hz: Tuple[float, float] = (20.0, 180.0),
    mid_hz: Tuple[float, float] = (180.0, 2000.0),
    high_hz: Tuple[float, float] = (2000.0, 12000.0),
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    D = librosa.stft(y=y, n_fft=n_fft, hop_length=hop_length, center=True)
    P = np.abs(D) ** 2
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    def band_sum(f0: float, f1: float) -> np.ndarray:
        f1 = min(f1, sr / 2.0)
        mask = (freqs >= f0) & (freqs < f1)
        if not np.any(mask):
            return np.zeros(P.shape[1], dtype=float)
        return P[mask, :].sum(axis=0)
    low = band_sum(*low_hz); mid = band_sum(*mid_hz); high = band_sum(*high_hz)
    return low, mid, high, P.shape[1]

def fix_len(x: np.ndarray, n: int) -> np.ndarray:
    x = np.asarray(x, dtype=float).reshape(-1)
    if len(x) == n:
        return x
    if len(x) < n:
        return np.pad(x, (0, n - len(x)), mode="edge") if len(x) else np.zeros(n, dtype=float)
    return x[:n]

PRESETS: Dict[str, Dict[str, float]] = {
    "boom": {"hl_rms":0.50,"hl_low":0.33,"hl_mid":0.25,"hl_high":0.25,"hl_centroid":0.25,"gamma":0.70,"pulse_decay":0.80},
    "punk": {"hl_rms":0.15,"hl_low":0.10,"hl_mid":0.10,"hl_high":0.10,"hl_centroid":0.08,"gamma":1.20,"pulse_decay":0.90},
}

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("-o","--out",default="out/controls.csv")
    ap.add_argument("--fps",type=float,default=30.0)
    ap.add_argument("--preset",choices=sorted(PRESETS.keys()),default="boom")
    ap.add_argument("--sr",type=int,default=0)
    ap.add_argument("--n_fft",type=int,default=2048)
    args = ap.parse_args()

    preset = PRESETS[args.preset]; fps = float(args.fps)
    audio_path = Path(args.audio)
    if not audio_path.exists(): raise FileNotFoundError(audio_path)
    target_sr = None if args.sr == 0 else int(args.sr)

    y, sr = librosa.load(str(audio_path), sr=target_sr, mono=True)
    hop = max(1, int(round(sr / fps)))

    rms = librosa.feature.rms(y=y, frame_length=args.n_fft, hop_length=hop)[0]
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr, n_fft=args.n_fft, hop_length=hop)[0]
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)

    low, mid, high, n_frames = band_energies_from_stft(y=y, sr=sr, hop_length=hop, n_fft=args.n_fft)
    rms = fix_len(rms, n_frames); centroid = fix_len(centroid, n_frames); onset_env = fix_len(onset_env, n_frames)

    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop)
    beat = np.zeros(n_frames, dtype=float)
    beat_frames = beat_frames[(beat_frames >= 0) & (beat_frames < n_frames)]
    beat[beat_frames] = 1.0

    # normalize
    rms01 = clamp_percentile_norm(rms)
    low01 = clamp_percentile_norm(low)
    mid01 = clamp_percentile_norm(mid)
    high01 = clamp_percentile_norm(high)
    onset01 = clamp_percentile_norm(onset_env)
    cent01 = clamp_percentile_norm(centroid)

    gamma = float(preset["gamma"])
    rms01 = power_curve(rms01, gamma); low01 = power_curve(low01, gamma); mid01 = power_curve(mid01, gamma)
    high01 = power_curve(high01, gamma); cent01 = power_curve(cent01, gamma)

    rms_s = exp_smooth(rms01, alpha_from_half_life(float(preset["hl_rms"]), fps))
    low_s = exp_smooth(low01, alpha_from_half_life(float(preset["hl_low"]), fps))
    mid_s = exp_smooth(mid01, alpha_from_half_life(float(preset["hl_mid"]), fps))
    high_s = exp_smooth(high01, alpha_from_half_life(float(preset["hl_high"]), fps))
    cent_s = exp_smooth(cent01, alpha_from_half_life(float(preset["hl_centroid"]), fps))

    decay = float(preset["pulse_decay"])
    pulse = np.zeros(n_frames, dtype=float)
    for i in range(n_frames):
        prev = pulse[i-1] * decay if i>0 else 0.0
        pulse[i] = max(float(onset01[i]), prev)

    times = (np.arange(n_frames) * hop) / float(sr)

    out_path = Path(args.out); out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["frame","time","rms","low","mid","high","onset","centroid","beat","pulse"])
        for i in range(n_frames):
            w.writerow([i, float(times[i]), float(rms_s[i]), float(low_s[i]), float(mid_s[i]),
                        float(high_s[i]), float(onset01[i]), float(cent_s[i]),
                        float(beat[i]), float(pulse[i])])
    print(f"Wrote: {out_path.resolve()}")
    print(f"Preset: {args.preset} | fps={fps} | sr={sr} | hop={hop} | frames={n_frames} | tempo≈{tempo:.2f}")

if __name__ == "__main__":
    main()
