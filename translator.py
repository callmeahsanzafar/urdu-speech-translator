"""
Offline Urdu <-> English translation baseline.

Design (honest scope):
- Exact / near-exact phrase lookup for a curated set of common sentences.
- Word-by-word dictionary fallback for words outside those phrases.
- Unknown words are marked [?word] instead of being silently invented.
- This is a baseline, NOT a general machine-translation system. It will not
  correctly translate arbitrary free-form sentences, idioms, or complex
  grammar. An optional LLM/API backend can be plugged in (see
  OptionalAPITranslator) but is never required for the offline demo.

Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Curated phrase pairs: (english, urdu, category)
# Sample / seed data for the baseline. Extend by adding rows here or loading
# a larger parallel corpus in future work.
# ---------------------------------------------------------------------------
PHRASES: list[tuple[str, str, str]] = [
    # Greetings / everyday
    ("hello", "السلام علیکم", "greetings"),
    ("good morning", "صبح بخیر", "greetings"),
    ("good evening", "شام بخیر", "greetings"),
    ("good night", "شب بخیر", "greetings"),
    ("how are you", "آپ کیسے ہیں", "greetings"),
    ("i am fine", "میں ٹھیک ہوں", "greetings"),
    ("thank you", "شکریہ", "greetings"),
    ("thank you very much", "بہت شکریہ", "greetings"),
    ("please", "براہ کرم", "greetings"),
    ("excuse me", "معاف کیجیے", "greetings"),
    ("what is your name", "آپ کا نام کیا ہے", "greetings"),
    ("my name is ahmed", "میرا نام احمد ہے", "greetings"),
    ("where are you from", "آپ کہاں سے ہیں", "greetings"),
    ("i am from pakistan", "میں پاکستان سے ہوں", "greetings"),
    ("see you tomorrow", "کل ملتے ہیں", "greetings"),
    ("welcome", "خوش آمدید", "greetings"),
    # Classroom / university
    ("i am a student", "میں ایک طالب علم ہوں", "education"),
    ("i study artificial intelligence", "میں مصنوعی ذہانت پڑھتا ہوں", "education"),
    ("when is the class", "کلاس کب ہے", "education"),
    ("the class starts at nine", "کلاس نو بجے شروع ہوتی ہے", "education"),
    ("please explain this topic", "براہ کرم یہ موضوع سمجھائیں", "education"),
    ("i do not understand", "مجھے سمجھ نہیں آئی", "education"),
    ("can you repeat that", "کیا آپ اسے دہرا سکتے ہیں", "education"),
    ("the exam is tomorrow", "امتحان کل ہے", "education"),
    ("i need help with my project", "مجھے اپنے پروجیکٹ میں مدد چاہیے", "education"),
    ("where is the library", "لائبریری کہاں ہے", "education"),
    # Travel / directions
    ("where is the bus stop", "بس اسٹاپ کہاں ہے", "travel"),
    ("how much is this", "یہ کتنے کا ہے", "travel"),
    ("this is too expensive", "یہ بہت مہنگا ہے", "travel"),
    ("turn left", "بائیں مڑیں", "travel"),
    ("turn right", "دائیں مڑیں", "travel"),
    ("go straight", "سیدھا جائیں", "travel"),
    ("i want to go to the airport", "میں ہوائی اڈے جانا چاہتا ہوں", "travel"),
    ("how far is it", "یہ کتنی دور ہے", "travel"),
    # Office / work
    ("the meeting is at ten", "میٹنگ دس بجے ہے", "office"),
    ("please send me the report", "براہ کرم مجھے رپورٹ بھیجیں", "office"),
    ("i will finish the work today", "میں آج کام مکمل کر لوں گا", "office"),
    ("we need more time", "ہمیں مزید وقت چاہیے", "office"),
    ("the deadline is friday", "آخری تاریخ جمعہ ہے", "office"),
    # Health / emergency
    ("i need a doctor", "مجھے ڈاکٹر کی ضرورت ہے", "health"),
    ("where is the hospital", "ہسپتال کہاں ہے", "health"),
    ("call an ambulance", "ایمبولینس بلائیں", "health"),
    ("i am not feeling well", "میری طبیعت ٹھیک نہیں ہے", "health"),
    ("please help me", "براہ کرم میری مدد کریں", "health"),
    # Daily needs
    ("i need water", "مجھے پانی چاہیے", "daily"),
    ("i am hungry", "مجھے بھوک لگی ہے", "daily"),
    ("what time is it", "کیا وقت ہوا ہے", "daily"),
    ("today is monday", "آج پیر ہے", "daily"),
    ("the weather is hot today", "آج موسم گرم ہے", "daily"),
    ("i want tea", "مجھے چائے چاہیے", "daily"),
    ("yes", "جی ہاں", "daily"),
    ("no", "نہیں", "daily"),
]

# Word-level dictionary for the fallback path: english -> urdu
WORDS_EN_UR: dict[str, str] = {
    "i": "میں", "you": "آپ", "he": "وہ", "she": "وہ", "we": "ہم", "they": "وہ",
    "am": "ہوں", "is": "ہے", "are": "ہیں", "was": "تھا",
    "a": "ایک", "the": "", "this": "یہ", "that": "وہ",
    "water": "پانی", "food": "کھانا", "tea": "چائے", "book": "کتاب",
    "school": "اسکول", "university": "یونیورسٹی", "teacher": "استاد",
    "student": "طالب علم", "friend": "دوست", "home": "گھر", "house": "گھر",
    "city": "شہر", "village": "گاؤں", "road": "سڑک", "market": "بازار",
    "today": "آج", "tomorrow": "کل", "yesterday": "کل", "now": "اب",
    "good": "اچھا", "bad": "برا", "big": "بڑا", "small": "چھوٹا",
    "new": "نیا", "old": "پرانا", "hot": "گرم", "cold": "ٹھنڈا",
    "want": "چاہتا ہوں", "need": "ضرورت ہے", "go": "جائیں", "come": "آئیں",
    "help": "مدد", "work": "کام", "time": "وقت", "day": "دن", "night": "رات",
    "morning": "صبح", "evening": "شام", "name": "نام", "what": "کیا",
    "where": "کہاں", "when": "کب", "why": "کیوں", "how": "کیسے",
    "and": "اور", "or": "یا", "but": "لیکن", "very": "بہت",
    "computer": "کمپیوٹر", "project": "پروجیکٹ", "report": "رپورٹ",
    "meeting": "میٹنگ", "class": "کلاس", "exam": "امتحان",
    "doctor": "ڈاکٹر", "hospital": "ہسپتال", "money": "پیسے",
    "pakistan": "پاکستان", "urdu": "اردو", "english": "انگریزی",
    "please": "براہ کرم", "thanks": "شکریہ", "yes": "جی ہاں", "no": "نہیں",
    "my": "میرا", "your": "آپ کا", "here": "یہاں", "there": "وہاں",
    "left": "بائیں", "right": "دائیں", "far": "دور", "near": "قریب",
}

# Reverse word dictionary (first English word wins for shared Urdu forms).
WORDS_UR_EN: dict[str, str] = {}
for _en, _ur in WORDS_EN_UR.items():
    if _ur and _ur not in WORDS_UR_EN:
        WORDS_UR_EN[_ur] = _en
# Multi-word Urdu entries above cannot be matched token-by-token; add the
# single-token forms that actually occur in Urdu input.
WORDS_UR_EN.update({
    "میں": "i", "آپ": "you", "ہم": "we", "ہے": "is", "ہیں": "are",
    "ہوں": "am", "ایک": "a", "یہ": "this", "وہ": "that",
    "پانی": "water", "کھانا": "food", "چائے": "tea", "کتاب": "book",
    "اسکول": "school", "یونیورسٹی": "university", "استاد": "teacher",
    "دوست": "friend", "گھر": "home", "شہر": "city", "بازار": "market",
    "آج": "today", "کل": "tomorrow", "اب": "now", "اچھا": "good",
    "بڑا": "big", "چھوٹا": "small", "نیا": "new", "گرم": "hot",
    "مدد": "help", "کام": "work", "وقت": "time", "دن": "day",
    "رات": "night", "صبح": "morning", "شام": "evening", "نام": "name",
    "کیا": "what", "کہاں": "where", "کب": "when", "کیوں": "why",
    "اور": "and", "لیکن": "but", "بہت": "very", "کمپیوٹر": "computer",
    "پروجیکٹ": "project", "رپورٹ": "report", "میٹنگ": "meeting",
    "کلاس": "class", "امتحان": "exam", "ڈاکٹر": "doctor",
    "ہسپتال": "hospital", "پاکستان": "pakistan", "اردو": "urdu",
    "انگریزی": "english", "شکریہ": "thank you", "نہیں": "no",
    "میرا": "my", "یہاں": "here", "وہاں": "there",
})

_PUNCT_RE = re.compile(r"[.,!?;:\"'()\[\]{}۔؟،؛]")


def normalize(text: str) -> str:
    """Lower-case, strip punctuation, collapse whitespace."""
    return " ".join(_PUNCT_RE.sub(" ", text.strip().lower()).split())


@dataclass
class TranslationResult:
    source: str
    translated: str
    direction: str          # "en->ur" or "ur->en"
    method: str             # "phrase" | "word-fallback" | "empty"
    unknown_words: list[str]

    def __str__(self) -> str:
        return self.translated


class OfflineTranslator:
    """Phrase-first, word-fallback offline translator (stdlib only)."""

    def __init__(self, phrases: list[tuple[str, str, str]] | None = None):
        self.phrases = phrases if phrases is not None else PHRASES
        self._en_to_ur = {normalize(en): ur for en, ur, _ in self.phrases}
        self._ur_to_en = {normalize(ur): en for en, ur, _ in self.phrases}

    # -- public API ---------------------------------------------------------
    def translate(self, text: str, direction: str = "auto") -> TranslationResult:
        if direction == "auto":
            direction = "ur->en" if self._looks_urdu(text) else "en->ur"
        if direction not in ("en->ur", "ur->en"):
            raise ValueError("direction must be 'en->ur', 'ur->en' or 'auto'")

        key = normalize(text)
        if not key:
            return TranslationResult(text, "", direction, "empty", [])

        table = self._en_to_ur if direction == "en->ur" else self._ur_to_en
        if key in table:
            return TranslationResult(text, table[key], direction, "phrase", [])

        # Longest contained phrase (helps e.g. "please, i need water").
        for phrase_key in sorted(table, key=len, reverse=True):
            if phrase_key and phrase_key in key and len(phrase_key) >= 8:
                rest = key.replace(phrase_key, " ").strip()
                if not rest:
                    return TranslationResult(text, table[phrase_key], direction, "phrase", [])

        return self._word_fallback(text, key, direction)

    def supported_phrases(self, direction: str = "en->ur") -> list[str]:
        table = self._en_to_ur if direction == "en->ur" else self._ur_to_en
        return sorted(table)

    # -- internals ----------------------------------------------------------
    @staticmethod
    def _looks_urdu(text: str) -> bool:
        # Urdu/Arabic Unicode block U+0600–U+06FF.
        return any("\u0600" <= ch <= "\u06ff" for ch in text)

    def _word_fallback(self, original: str, key: str, direction: str) -> TranslationResult:
        dictionary = WORDS_EN_UR if direction == "en->ur" else WORDS_UR_EN
        out: list[str] = []
        unknown: list[str] = []
        for token in key.split():
            if token in dictionary:
                if dictionary[token]:  # skip empty mappings such as "the"
                    out.append(dictionary[token])
            else:
                unknown.append(token)
                out.append(f"[?{token}]")
        return TranslationResult(
            original, " ".join(out), direction, "word-fallback", unknown
        )


class OptionalAPITranslator:
    """
    Placeholder for an optional LLM / translation-API backend.

    Honest limit: no network call is implemented here, because that needs a
    provider, an API key, and a billing decision by the project owner.
    To enable it later: read the key from an environment variable (never
    hard-code it), send the text with an explicit source/target language,
    and fall back to OfflineTranslator on any error or timeout.
    """

    def __init__(self, api_key_env: str = "TRANSLATION_API_KEY"):
        import os

        self.api_key_present = bool(os.environ.get(api_key_env))

    def translate(self, text: str, direction: str = "auto") -> TranslationResult:
        raise NotImplementedError(
            "Optional API backend is not configured. "
            "Use OfflineTranslator, or implement the provider call here "
            "with a key supplied via an environment variable."
        )
