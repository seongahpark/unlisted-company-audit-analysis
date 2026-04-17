"""
config.py — Load API keys and settings from .env / st.secrets.

Priority:
  1. st.secrets  (Streamlit Cloud deployment)
  2. .env file   (local development via python-dotenv)
  3. env vars    (CI / containers)
"""

from __future__ import annotations
import os
import json
from pathlib import Path
from cryptography.fernet import Fernet

KEY_FILE = Path(".keys.enc")
MASTER_KEY_FILE = Path(".master.key")

def _get_or_create_master_key() -> bytes:
    if MASTER_KEY_FILE.exists():
        with open(MASTER_KEY_FILE, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(MASTER_KEY_FILE, "wb") as f:
        f.write(key)
    return key

def save_config(dart_key: str, openai_key: str) -> None:
    """Save keys to an encrypted local file."""
    fernet = Fernet(_get_or_create_master_key())
    data = json.dumps({"dart_api_key": dart_key, "openai_api_key": openai_key}).encode()
    encrypted = fernet.encrypt(data)
    with open(KEY_FILE, "wb") as f:
        f.write(encrypted)


def load_config() -> dict:
    """Return a config dict prioritizing encrypted local storage, then secrets/env."""
    cfg = {
        "dart_api_key": "",
        "openai_api_key": "",
        "openai_model": "gpt-4o",
    }
    
    # ── 1. Try local encrypted file first ─────────────────────────────────────
    if KEY_FILE.exists():
        try:
            fernet = Fernet(_get_or_create_master_key())
            with open(KEY_FILE, "rb") as f:
                decrypted = fernet.decrypt(f.read())
            enc_cfg = json.loads(decrypted)
            cfg["dart_api_key"] = enc_cfg.get("dart_api_key", "")
            cfg["openai_api_key"] = enc_cfg.get("openai_api_key", "")
        except Exception:
            pass

    # ── 2. Try st.secrets or Environment if encrypted not found or blank ────────
    if not cfg["dart_api_key"] or not cfg["openai_api_key"]:
        try:
            import streamlit as st
            dart_s    = st.secrets.get("DART_API_KEY", "")
            openai_s  = st.secrets.get("OPENAI_API_KEY", "")
            if dart_s and not cfg["dart_api_key"]: cfg["dart_api_key"] = dart_s
            if openai_s and not cfg["openai_api_key"]: cfg["openai_api_key"] = openai_s
        except Exception:
            pass

        if not cfg["dart_api_key"] or not cfg["openai_api_key"]:
            try:
                from dotenv import load_dotenv
                load_dotenv(override=False)
            except ImportError:
                pass
            dart_env   = os.getenv("DART_API_KEY", "")
            openai_env = os.getenv("OPENAI_API_KEY", "")
            if dart_env and not cfg["dart_api_key"]: cfg["dart_api_key"] = dart_env
            if openai_env and not cfg["openai_api_key"]: cfg["openai_api_key"] = openai_env

    return cfg

