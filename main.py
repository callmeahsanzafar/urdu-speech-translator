#!/usr/bin/env python3
"""
Urdu <-> English speech-to-speech translator — command-line entry point.

Offline text mode (standard library only):
    python3 main.py --demo
    python3 main.py --translate "I need water" --direction en->ur
    python3 main.py --translate "مجھے پانی چاہیے" --direction ur->en
    python3 main.py --interactive

Optional audio mode (needs Whisper / a TTS backend, see speech.py):
    python3 main.py --audio recording.wav --direction ur->en --speak
    python3 main.py --status
"""

from __future__ import annotations

import argparse
import sys

from speech import DependencyMissing, speak, speech_status, transcribe_audio
from translator import OfflineTranslator

DEMO_EN = [
    "Hello",
    "How are you?",
    "I study artificial intelligence",
    "Where is the library?",
    "Please send me the report",
    "I need a doctor",
    "I want tea",
    # Outside the phrase table on purpose: shows the word fallback + unknowns.
    "My friend needs a computer",
]
DEMO_UR = [
    "السلام علیکم",
    "آپ کیسے ہیں؟",
    "امتحان کل ہے",
    "مجھے پانی چاہیے",
    "ہسپتال کہاں ہے؟",
]


def run_demo(translator: OfflineTranslator) -> None:
    print("=== Urdu <-> English translator: offline text demo ===")
    print("(phrase/dictionary baseline; unknown words are marked [?word])\n")
    print("--- English -> Urdu ---")
    for sentence in DEMO_EN:
        result = translator.translate(sentence, "en->ur")
        print(f"EN: {sentence}\nUR: {result.translated}   [{result.method}]")
    print("\n--- Urdu -> English ---")
    for sentence in DEMO_UR:
        result = translator.translate(sentence, "ur->en")
        print(f"UR: {sentence}\nEN: {result.translated}   [{result.method}]")
    print("\nDemo finished. Audio path: python3 main.py --status")


def run_interactive(translator: OfflineTranslator) -> None:
    print("Type a sentence in English or Urdu. Direction is auto-detected.")
    print("Type 'quit' to exit.")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if line.lower() in ("quit", "exit"):
            return
        if not line:
            continue
        result = translator.translate(line, "auto")
        note = f"  unknown: {', '.join(result.unknown_words)}" if result.unknown_words else ""
        print(f"[{result.direction} | {result.method}] {result.translated}{note}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Urdu <-> English translator")
    parser.add_argument("--demo", action="store_true", help="run the offline text demo")
    parser.add_argument("--interactive", action="store_true", help="interactive text mode")
    parser.add_argument("--translate", metavar="TEXT", help="translate one sentence")
    parser.add_argument("--audio", metavar="FILE",
                        help="transcribe an audio file with Whisper (optional dep), then translate")
    parser.add_argument("--direction", default="auto",
                        choices=["auto", "en->ur", "ur->en"])
    parser.add_argument("--speak", action="store_true",
                        help="speak the translation aloud (optional TTS backend)")
    parser.add_argument("--status", action="store_true",
                        help="show which optional speech components are installed")
    args = parser.parse_args(argv)

    translator = OfflineTranslator()

    if args.status:
        for name, present in speech_status().items():
            print(f"{name}: {present}")
        return 0

    if args.audio:
        source_lang = {"ur->en": "ur", "en->ur": "en"}.get(args.direction)
        try:
            heard = transcribe_audio(args.audio, language=source_lang)
        except DependencyMissing as exc:
            print(f"Audio mode unavailable: {exc}", file=sys.stderr)
            return 2
        print(f"Heard: {heard}")
        result = translator.translate(heard, args.direction)
        print(f"[{result.direction} | {result.method}] {result.translated}")
        if args.speak:
            return _speak(result.translated, result.direction)
        return 0

    if args.translate:
        result = translator.translate(args.translate, args.direction)
        print(result.translated)
        if result.unknown_words:
            print(f"(unknown words: {', '.join(result.unknown_words)})", file=sys.stderr)
        if args.speak:
            return _speak(result.translated, result.direction)
        return 0

    if args.interactive:
        run_interactive(translator)
        return 0

    # Default: the offline demo, so running with no arguments always works.
    run_demo(translator)
    return 0


def _speak(text: str, direction: str) -> int:
    target_lang = "ur" if direction == "en->ur" else "en"
    try:
        backend = speak(text, language=target_lang)
    except DependencyMissing as exc:
        print(f"TTS unavailable: {exc}", file=sys.stderr)
        return 2
    print(f"(spoken via {backend})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
