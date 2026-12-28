#!/usr/bin/env python3
"""
Latency measurement for the translation pipeline.

Measures what can honestly be measured on this machine:
- Offline translation latency (always runnable, stdlib only).
- Whisper STT / TTS latency only if those optional components are present
  AND an audio file is supplied; otherwise reported as "not measured".

    python3 latency.py
    python3 latency.py --rounds 200 --json
    python3 latency.py --audio sample.wav     # optional Whisper timing
"""

from __future__ import annotations

import argparse
import json
import statistics
import time

from speech import DependencyMissing, speech_status, transcribe_audio
from translator import PHRASES, OfflineTranslator


def measure_translation(rounds: int) -> dict[str, object]:
    translator = OfflineTranslator()
    sentences = [en for en, _, _ in PHRASES]
    samples_ms: list[float] = []
    for _ in range(rounds):
        for sentence in sentences:
            start = time.perf_counter()
            translator.translate(sentence, "en->ur")
            samples_ms.append((time.perf_counter() - start) * 1000.0)
    samples_ms.sort()
    p95_index = min(len(samples_ms) - 1, int(0.95 * len(samples_ms)))
    return {
        "component": "offline translation (phrase/dictionary)",
        "sentences_per_round": len(sentences),
        "rounds": rounds,
        "total_calls": len(samples_ms),
        "mean_ms": round(statistics.mean(samples_ms), 4),
        "median_ms": round(statistics.median(samples_ms), 4),
        "p95_ms": round(samples_ms[p95_index], 4),
        "max_ms": round(samples_ms[-1], 4),
    }


def measure_stt(audio_path: str | None) -> dict[str, object]:
    if not audio_path:
        return {"component": "Whisper STT", "status": "not measured (no --audio file given)"}
    start = time.perf_counter()
    try:
        text = transcribe_audio(audio_path)
    except DependencyMissing as exc:
        return {"component": "Whisper STT", "status": f"not measured ({exc})"}
    elapsed = time.perf_counter() - start
    return {
        "component": "Whisper STT",
        "audio_file": audio_path,
        "elapsed_seconds_including_model_load": round(elapsed, 3),
        "transcript_chars": len(text),
        "note": "First call includes model loading; run again for warm timing.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline latency measurement")
    parser.add_argument("--rounds", type=int, default=50)
    parser.add_argument("--audio", metavar="FILE", help="optional audio file for STT timing")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()

    report = {
        "translation": measure_translation(max(1, args.rounds)),
        "stt": measure_stt(args.audio),
        "speech_components_present": speech_status(),
        "note": (
            "Translation numbers cover only the offline baseline on this "
            "machine. End-to-end speech-to-speech latency additionally "
            "includes recording, STT, and TTS, which depend on optional "
            "components and hardware."
        ),
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        t = report["translation"]
        print("=== Latency report ===")
        print(f"Offline translation: {t['total_calls']} calls "
              f"({t['sentences_per_round']} sentences x {t['rounds']} rounds)")
        print(f"  mean {t['mean_ms']} ms | median {t['median_ms']} ms | "
              f"p95 {t['p95_ms']} ms | max {t['max_ms']} ms")
        print(f"STT: {report['stt']}")
        print(f"Speech components present: {report['speech_components_present']}")
        print(report["note"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
