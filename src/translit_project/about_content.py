"""Slide-style content for the About / NLP pipeline walkthrough tab."""

from __future__ import annotations

SLIDES = [
    {
        "title": "Problem & Goal",
        "bullets": [
            "Translate the idea of Russian Cyrillic transliteration into Latin script.",
            "Preserve lexical meaning and readability, not just a rough transcription.",
            "Show how a character-level NLP system can learn patterns from data.",
        ],
    },
    {
        "title": "Dataset Overview",
        "bullets": [
            "The project uses cleaned transliteration pairs from Russian Wiktionary via Kaikki.org.",
            "The dataset includes nouns, verbs, adjectives, and multi-word phrases.",
            "The model was trained on ~990,809 cleaned pairs.",
        ],
    },
    {
        "title": "Preprocessing",
        "bullets": [
            "Extraction and deduplication reduce noisy entries.",
            "Lowercase normalization makes the training set consistent.",
            "Stress marks and noise are removed and scientific diacritics become English-style forms.",
            "Examples: š → sh, ž → zh, č → ch.",
        ],
    },
    {
        "title": "EDA",
        "bullets": [
            "Sequence length distributions show why character-level methods are effective.",
            "Russian median length is about 10 characters and Latin output is often slightly longer.",
            "That makes n-gram context useful for decisions like ch vs sh.",
        ],
    },
    {
        "title": "Baseline",
        "bullets": [
            "The rule-based baseline uses the iuliia library.",
            "It performs well on many common cases but is hand-crafted.",
            "The benchmark reported ~77% exact-match accuracy.",
        ],
    },
    {
        "title": "Model Architecture",
        "bullets": [
            "The statistical model uses a 3-level fallback:",
            "1. Exact Map → full-word training vocabulary",
            "2. Character Map → learned per-character mapping",
            "3. Context Map → trigram window around the character",
        ],
    },
    {
        "title": "Evaluation",
        "bullets": [
            "The learned model reached ~68% exact-match accuracy.",
            "That is slightly below the rule-based baseline, but it demonstrates data-driven learning.",
            "The tradeoff is clear: hand-crafted precision vs automatic discovery of patterns.",
        ],
    },
    {
        "title": "Live Demo",
        "bullets": [
            "Switch to the Transliteration tab to try words live.",
            "Use the Demo tab for curated examples and surprise samples.",
            "Open the Logs tab to review what was run during the presentation.",
        ],
    },
]
