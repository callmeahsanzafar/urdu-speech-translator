# Final Year Project Proposal

## Title

**Urdu ↔ English Speech-to-Speech Translator: An Offline-First Modular
Pipeline with Optional Neural Speech Components**

Department of Artificial Intelligence — BS Artificial Intelligence,
8th Semester

## Abstract

Spoken communication between Urdu and English speakers is a daily need in
Pakistani classrooms, offices, hospitals, and travel settings, yet most
available translation tools require continuous internet access and offer
little transparency about their failures. This project designs and
implements a modular speech-to-speech translation pipeline with three
stages: speech-to-text, text translation, and text-to-speech. The
translation core is an offline phrase-and-dictionary baseline covering
common everyday sentences in both directions, with explicit marking of
unknown words rather than invented output. Speech recognition is provided
by an optional Whisper integration and speech synthesis by optional
pyttsx3/espeak backends, each degrading gracefully when unavailable, so the
system remains demonstrable in text mode on any machine. The project also
includes a latency-measurement harness and an evaluation plan covering
phrase coverage, translation quality, speech-recognition word error rate,
and end-to-end latency. The expected outcome is a working, honestly scoped
prototype that establishes the architecture into which a neural machine
translation model can later be inserted.

**Keywords:** speech-to-speech translation, Urdu, Whisper, machine
translation baseline, text-to-speech, offline systems

## Objectives

1. To design a modular three-stage speech-to-speech pipeline
   (STT → translation → TTS) in which each stage can be tested and replaced
   independently.
2. To implement an offline Urdu ↔ English translation baseline for common
   everyday sentences that runs with no internet connection and no
   third-party packages.
3. To integrate optional neural speech recognition (Whisper) and speech
   synthesis (pyttsx3/espeak) with clear reporting when components are
   absent.
4. To measure per-stage latency and define a reproducible evaluation plan
   for coverage, translation quality, and recognition error.
5. To document the system's limits honestly and define the path to a
   neural translation backend.

## Scope

**In scope**

- Bidirectional translation (Urdu → English and English → Urdu) for a
  curated set of common sentences in greetings, education, travel, office,
  health/emergency, and daily-needs domains, with word-level fallback.
- Text-mode interface (demo, single-sentence, interactive) runnable
  offline with the Python standard library only.
- Optional audio input via Whisper transcription of recorded files, and
  optional spoken output via pyttsx3/espeak.
- Latency measurement script and unit tests for the translation core.

**Out of scope (current phase)**

- General-purpose translation of arbitrary free-form text at production
  quality; the baseline's limits are documented rather than hidden.
- Roman Urdu input, real-time streaming recognition, and speaker
  diarization.
- Training a neural MT model from scratch; instead, a documented backend
  slot is provided for a future model or API.
- Mobile application packaging.

## Methodology

1. **Requirements and data preparation.** Compile a seed set of common
   everyday sentence pairs and a bilingual word dictionary; define domains
   and sentence categories. Identify public corpora (parallel text and
   Urdu speech) for later evaluation, checking licences before use.
2. **Translation baseline.** Implement normalization (casing, punctuation),
   exact phrase lookup, contained-phrase matching, and a word-dictionary
   fallback that marks unknown words. Auto-detect direction from script.
3. **Speech integration.** Wrap Whisper for transcription with an explicit
   language hint, and pyttsx3/espeak for synthesis, behind small interfaces
   that report missing dependencies instead of failing obscurely.
4. **Interfaces.** Build a command-line interface exposing demo,
   interactive, single-sentence, audio, and component-status modes.
5. **Measurement.** Implement a latency harness (mean/median/p95 over
   repeated calls) and unit tests; record test recordings for STT
   evaluation when hardware and speakers are available.
6. **Evaluation and documentation.** Execute the evaluation plan (coverage,
   BLEU/chrF plus human adequacy on held-out data, WER for STT, latency),
   and document architecture, limits, and future work.

## Timeline

| Weeks | Milestone |
|---|---|
| 1–2 | Literature review; requirements; seed phrase/dictionary data |
| 3–4 | Offline translation core; unit tests |
| 5–6 | CLI (demo, interactive, single-sentence modes) |
| 7–8 | Whisper STT integration; recorded test sentences |
| 9–10 | TTS integration; end-to-end audio path |
| 11–12 | Latency harness; evaluation runs (coverage, quality, WER) |
| 13–14 | Documentation, proposal/report writing, presentation preparation |
| 15–16 | Final testing, viva preparation, submission |

## Expected Outcomes

- A runnable prototype that translates common Urdu and English sentences in
  both directions offline, demonstrable in text mode on any machine with
  Python 3.10+.
- An optional end-to-end speech path (recorded speech in, spoken
  translation out) when Whisper and a TTS backend are installed.
- Measured translation-stage latency on stated hardware, and a defined,
  reproducible evaluation protocol for coverage, translation quality, and
  speech-recognition error — with results reported as measured, including
  failure cases such as unknown vocabulary.
- A documented architecture and backend slot enabling future replacement of
  the baseline with a neural machine translation model, Roman Urdu support,
  and a mobile/web front end.
