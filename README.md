# Urdu ↔ English Speech-to-Speech Translator

A speech-to-speech translation pipeline for Urdu and English, built as an
8th-semester BS Artificial Intelligence final-year project. The pipeline has
three stages — speech recognition, translation, and speech synthesis — and
each stage can run independently, so the system is demonstrable even on a
machine with no internet connection and no extra packages installed.

## Problem

Urdu is spoken by tens of millions of people, yet everyday spoken
communication with English speakers — in classrooms, offices, hospitals, and
while travelling — still depends on a human interpreter or on typing into a
translation app. Existing tools generally require an internet connection and
are not designed around common Pakistani everyday sentences. This project
builds a modular pipeline that (a) works offline for a defined set of common
sentences, (b) accepts spoken input and produces spoken output when the
optional speech components are installed, and (c) is honest about what it
cannot yet translate instead of silently producing wrong output.

## Architecture

```
 microphone / audio file
        │
        ▼
 ┌────────────────┐   optional: OpenAI Whisper (speech.py)
 │  Speech-to-Text │   language hint: "ur" or "en"
 └───────┬────────┘
         │  text
         ▼
 ┌────────────────┐   translator.py
 │   Translation   │   1) curated phrase table (common sentences)
 │                 │   2) word-dictionary fallback, unknowns marked [?word]
 │                 │   3) optional LLM/API backend slot (not configured)
 └───────┬────────┘
         │  translated text
         ▼
 ┌────────────────┐   optional: pyttsx3 or espeak-ng (speech.py)
 │  Text-to-Speech │
 └───────┬────────┘
         ▼
      speaker
```

Direction (`en->ur` / `ur->en`) can be given explicitly or auto-detected
from the script of the input text (Urdu/Arabic Unicode block vs. Latin).

### Modules

| File | Role |
|---|---|
| `translator.py` | Offline phrase/dictionary translation baseline; optional API backend slot |
| `speech.py` | Whisper STT and pyttsx3/espeak TTS wrappers with graceful degradation |
| `main.py` | CLI: offline demo, interactive text mode, single-sentence and audio modes |
| `latency.py` | Latency measurement for translation (and STT when available) |
| `test_translator.py` | Unit tests for the offline translator |
| `requirements-optional.txt` | Optional speech dependencies (not needed for the demo) |

## How to run

Requirements for the core demo: **Python 3.10+ only** (standard library).

```bash
cd urdu-speech-translator

# Offline text demo (both directions, including a fallback example)
python3 main.py --demo

# Translate one sentence (direction auto-detected if omitted)
python3 main.py --translate "I need water" --direction en->ur
python3 main.py --translate "مجھے پانی چاہیے" --direction ur->en

# Interactive mode: type English or Urdu sentences
python3 main.py --interactive

# Latency measurement
python3 latency.py
python3 latency.py --rounds 200 --json

# Unit tests
python3 -m unittest -v

# Which optional speech components are present on this machine?
python3 main.py --status
```

### Optional audio path

```bash
pip install -r requirements-optional.txt   # Whisper + pyttsx3
# also install ffmpeg (system package) — Whisper needs it to read audio
# alternative TTS: install espeak-ng from your OS package manager

# Transcribe a recording, translate it, and speak the result
python3 main.py --audio recording.wav --direction ur->en --speak
python3 main.py --audio recording.wav --direction en->ur --speak

# Time the STT stage on a real recording
python3 latency.py --audio recording.wav
```

If Whisper or a TTS backend is missing, the program says so explicitly and
points back to the text mode; it never pretends audio was processed.

## Tech stack

- **Language:** Python 3.10+ (standard library for the core)
- **STT (optional):** OpenAI Whisper (`base` model by default), ffmpeg
- **Translation:** curated phrase table + bilingual word dictionary (offline
  baseline); optional LLM/translation-API backend slot in
  `OptionalAPITranslator`
- **TTS (optional):** pyttsx3 (OS voices) or espeak-ng
- **Testing:** `unittest`

## Dataset

The offline baseline ships with a small **seed phrase set** written for this
project: 52 common sentence pairs across greetings, education, travel,
office, health/emergency, and daily needs, plus a bilingual word dictionary
(86 English→Urdu entries, with a reverse Urdu→English table). This is sample/seed data for
demonstration and testing — it is **not** a large parallel corpus and does
not by itself make the system a general-purpose translator.

For evaluation and future training, suitable public resources to use (with
their licences checked before use) include:

- Urdu–English parallel corpora such as the OPUS collection subsets
  containing Urdu.
- Common Voice (Urdu) for speech-recognition evaluation.
- A locally recorded test set of the target everyday sentences, recorded by
  several speakers, for end-to-end speech evaluation.

## Evaluation plan

No accuracy figure is claimed for the current baseline; the following plan
is how it will be measured:

1. **Phrase coverage:** percentage of a held-out list of everyday sentences
   (not in the phrase table) translated by phrase match vs. word fallback
   vs. containing unknown words.
2. **Translation quality:** BLEU/chrF against reference translations on a
   held-out parallel test set, reported separately for the phrase baseline
   and for any future neural/API backend; plus human adequacy ratings
   (1–5) by bilingual evaluators on a sample.
3. **STT quality:** word error rate (WER) of Whisper on recorded Urdu and
   English test sentences, per model size (`tiny`/`base`/`small`).
4. **End-to-end latency:** per-stage timing with `latency.py` (translation
   measured now; STT/TTS measured once the optional components and test
   recordings are available), reported as mean/median/p95 on stated
   hardware.
5. **Robustness checks:** empty input, mixed-script input, punctuation and
   casing variations, unknown vocabulary (must be marked, not invented).

## Honest limits

- The offline translator is a **phrase/dictionary baseline**. It handles the
  curated common sentences correctly and degrades to word-by-word output —
  with unknown words explicitly marked `[?word]` — outside them. It does
  not model Urdu/English grammar, word order changes, idioms, or context,
  so arbitrary free-form sentences will often be wrong or incomplete.
- Roman Urdu input (e.g. "mujhe pani chahiye") is **not** supported yet;
  Urdu input must be in Urdu script.
- Whisper and TTS quality depend on the optional components, model size,
  microphone/recording quality, and available OS voices. espeak Urdu, where
  available, sounds robotic; no native-speaker quality is claimed.
- The optional LLM/API translation backend is a documented slot, not a
  configured integration: it needs a provider choice and an API key
  supplied via environment variable.
- Gendered Urdu verb forms in the phrase table use one form (e.g.
  "میں … چاہتا ہوں"); speaker-gender variants are future work.

## Future scope

- Replace/augment the baseline with a fine-tuned neural MT model
  (e.g. a multilingual sequence-to-sequence model) trained or adapted on
  Urdu–English parallel data, keeping the offline phrase table as a
  fast path for emergency/common sentences.
- Roman Urdu input support via transliteration.
- Streaming speech recognition for lower perceived latency, and voice
  activity detection for hands-free conversation mode.
- Speaker-gender and formality (آپ/تم) handling in generated Urdu.
- A mobile/web front end with push-to-talk, conversation history, and
  downloadable offline models.
- Domain packs (medical, university, travel) expanding the phrase table
  with professionally reviewed translations.
