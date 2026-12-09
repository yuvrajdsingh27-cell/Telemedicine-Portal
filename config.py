"""Central configuration. Change branding, locale and integrations here.

Values can be overridden with environment variables (handy for Docker or CI).
Secrets such as API keys belong in .streamlit/secrets.toml (see README).
"""
from __future__ import annotations

import os
from pathlib import Path

# ── Branding ────────────────────────────────────────────────────────────────
APP_NAME = os.getenv("APP_NAME", "CareSphere")
APP_TAGLINE = "Premium virtual care — consult, diagnose and heal from anywhere."
APP_ICON = "🩺"

# ── Locale ──────────────────────────────────────────────────────────────────
TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")
CURRENCY = "₹"
CURRENCY_PDF = "Rs."          # core PDF fonts cannot render the rupee glyph
EMERGENCY_NUMBER = "112"      # India national emergency number
MENTAL_HEALTH_HELPLINE = "14416"  # Tele-MANAS (Govt. of India), 24x7

# ── Billing ─────────────────────────────────────────────────────────────────
PLATFORM_FEE = 49.0           # flat fee added to every booking
GST_RATE = 0.18               # GST applied to the platform fee
REFUND_WINDOW_HOURS = 2       # full refund if cancelled this many hours ahead

# ── Storage ─────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.getenv("TELEMED_DB_PATH", BASE_DIR / "data" / "telemed.db"))
MAX_UPLOAD_MB = 10

# ── Video ───────────────────────────────────────────────────────────────────
# Any Jitsi-compatible server works. For production use a self-hosted Jitsi
# or Jitsi-as-a-Service (8x8) domain instead of the public meet.jit.si.
VIDEO_BASE_URL = os.getenv("VIDEO_BASE_URL", "https://meet.jit.si")

# ── Security ────────────────────────────────────────────────────────────────
PBKDF2_ITERATIONS = 200_000
MAX_FAILED_LOGINS = 5
LOCKOUT_MINUTES = 15

# ── Optional AI assistant (Anthropic Claude) ────────────────────────────────
DEFAULT_AI_MODEL = "claude-sonnet-5-5"

SPECIALTIES = [
    "General Physician",
    "Cardiologist",
    "Dermatologist",
    "Pediatrician",
    "Psychiatrist",
    "Gynecologist",
    "Orthopedic",
    "ENT Specialist",
    "Neurologist",
    "Endocrinologist",
    "Pulmonologist",
    "Gastroenterologist",
]

SPECIALTY_ICONS = {
    "General Physician": "🩺",
    "Cardiologist": "❤️",
    "Dermatologist": "🧴",
    "Pediatrician": "🧸",
    "Psychiatrist": "🧠",
    "Gynecologist": "🌸",
    "Orthopedic": "🦴",
    "ENT Specialist": "👂",
    "Neurologist": "⚡",
    "Endocrinologist": "🧪",
    "Pulmonologist": "🫁",
    "Gastroenterologist": "🍽️",
}

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown"]
GENDERS = ["Female", "Male", "Non-binary", "Prefer not to say"]
CONSULT_MODES = {"video": "Video call", "audio": "Audio call", "chat": "Chat"}
RECORD_CATEGORIES = ["Lab report", "Imaging", "Prescription", "Discharge summary", "Vaccination", "Insurance", "Other"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def get_secret(name: str, default: str | None = None) -> str | None:
    """Read a value from st.secrets or the environment without crashing."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        return st.secrets.get(name, default)  # type: ignore[no-any-return]
    except Exception:
        return default
