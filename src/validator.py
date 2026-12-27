"""Shared design tokens, presets, and validation helper for Streamlit & Tkinter UIs."""

from dataclasses import dataclass
from typing import Dict, List, Optional

from src.basic import TT_IDENTIFIER, Token, run

# Unified Dark AI Theme shared identically between Streamlit and Tkinter
THEME = {
    "bg": "#0B1120",
    "surface": "#111827",
    "input_bg": "#0F172A",
    "border": "#1E293B",
    "accent": "#22D3EE",
    "accent_2": "#8B5CF6",
    "success": "#10B981",
    "success_bg": "#0D2B24",
    "error": "#EF4444",
    "error_bg": "#2D1216",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
}

PRESETS: Dict[str, str] = {
    "Valid Prompt": (
        "You are a helpful {role}. Explain {topic} in a {tone} tone "
        "for {audience} in under {word_limit} words."
    ),
    "RAG System Prompt": (
        "Answer the user question using ONLY the provided context.\n\n"
        "Context:\n{context}\n\n"
        "Question: {question}\n"
        "Language: {language}"
    ),
    "Missing '}' Error": "Summarize the article about {topic for {audience}.",
    "Unexpected '}' Error": "Translate this sentence to Arabic}: {text}",
    "Empty '{}' Error": "Generate 3 ideas for {} marketing campaigns.",
}


@dataclass
class ValidationResult:
    is_valid: bool
    error_message: Optional[str]
    tokens: List[Token]
    placeholders: List[str]
    unique_placeholders: List[str]


def validate_template(text: str) -> ValidationResult:
    if not text.strip():
        return ValidationResult(
            is_valid=False,
            error_message="Input Error: Prompt template cannot be empty",
            tokens=[],
            placeholders=[],
            unique_placeholders=[],
        )

    tokens, err = run(text)
    if err:
        return ValidationResult(
            is_valid=False,
            error_message=err.as_string(),
            tokens=[],
            placeholders=[],
            unique_placeholders=[],
        )

    placeholders = [tok.value for tok in tokens if tok.type == TT_IDENTIFIER]
    unique_placeholders = list(dict.fromkeys(placeholders))
    return ValidationResult(
        is_valid=True,
        error_message=None,
        tokens=tokens,
        placeholders=placeholders,
        unique_placeholders=unique_placeholders,
    )


def render_template(text: str, values: Dict[str, str]) -> str:
    rendered = text
    for key, val in values.items():
        if val.strip():
            rendered = rendered.replace(f"{{{key}}}", val)
    return rendered
