"""
dart_client.py — Wraps OpenDartReader to fetch audit reports for unlisted companies.

Flow:
  1. search_corp_code(corp_name)   → DART corp_code
  2. get_latest_report(corp_code)  → (rcept_no, report_meta dict)
  3. download_report_text(rcept_no) → raw text extracted from PDF attachment

OpenDartReader docs: https://opendartreader.readthedocs.io/
"""

from __future__ import annotations

import io
import os
import re
import tempfile
import zipfile
from typing import Optional

import requests


# ── Optional heavy deps — graceful fallback messages ─────────────────────────
try:
    import OpenDartReader as odr   # pip install OpenDartReader
    _ODA_AVAILABLE = True
except ImportError:
    _ODA_AVAILABLE = False

try:
    import pdfplumber
    _PDF_AVAILABLE = True
except ImportError:
    _PDF_AVAILABLE = False


# ── Demo text is completely removed to enforce strict data pipelines ─────────

class DartClient:
    """High-level wrapper around OpenDartReader for audit-report retrieval."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key
        self._dart: Optional[object] = None
        self._init_error: Optional[str] = None

        if not _ODA_AVAILABLE:
            self._init_error = "OpenDartReader library not installed."
            return

        if not api_key:
            self._init_error = "DART API Key is missing."
            return

        try:
            # Note: In this environment, OpenDartReader is imported as the class itself,
            # not as a module containing the class.
            if isinstance(odr, type):
                self._dart = odr(api_key)
            else:
                self._dart = odr.OpenDartReader(api_key)
        except Exception as exc:
            self._dart = None
            self._init_error = str(exc)

    @property
    def is_valid(self) -> bool:
        """Return True if the DART client is successfully initialized."""
        return self._dart is not None

    @property
    def error_message(self) -> str:
        """Return the initialization error message if any."""
        return self._init_error or ""

    # ── Public API ────────────────────────────────────────────────────────────

    def search_corp_code(self, corp_name: str) -> Optional[str]:
        """Return DART corp_code for *corp_name*, or None if not found."""
        if not self._dart:
            return None
        
        # ── Clean the name: Remove demo suffixes and whitespace ──────────────
        target_name = corp_name.replace(" (데모)", "").replace("(데모)", "").strip()
        if not target_name:
            return None

        try:
            # Note: Method naming varies between OpenDartReader versions.
            # Most modern ones use .find_corp_code() or .corp_code().
            if hasattr(self._dart, "find_corp_code"):
                result = self._dart.find_corp_code(target_name)
            elif hasattr(self._dart, "corp_code"):
                result = self._dart.corp_code(target_name)
            else:
                return None
            
            # ── Handle various return types (String, List, Series, etc.) ──────
            if result is None:
                return None

            # Extract the first valid string if it's a collection
            if isinstance(result, (list, tuple)) and len(result) > 0:
                return str(result[0])
            
            # Handle Pandas-like objects
            if hasattr(result, "iloc"): 
                if hasattr(result, "empty") and result.empty:
                    return None
                return str(result.iloc[0])
            
            # Basic string return
            return str(result) if result else None

        except Exception:
            return None

    def get_latest_report(self, corp_code: str, year: int = 2024) -> Optional[dict]:
        """
        Return metadata dict for the most recent external audit report.

        Tries kind='F' (감사보고서) first; falls back to 'A' (사업보고서).
        Returns None when no report is found.
        """
        if not self._dart:
            return None
        try:
            for kind in ("F", "A"):
                df = self._dart.list(corp_code, start=f"{year-1}0101", end=f"{year}1231", kind=kind)
                if df is not None and not df.empty:
                    row = df.sort_values("rcept_dt", ascending=False).iloc[0]
                    return row.to_dict()
            return None
        except Exception:
            return None

    def download_report_text(self, rcept_no: str) -> tuple[str, Optional[bytes], Optional[str]]:
        """
        Download attached files for *rcept_no* and extract text from the PDF.
        Strict Mode: Raises exceptions on failure.
        Returns: (extracted_text, raw_bytes, filename)
        """
        if not self._dart:
            raise ValueError("DART 클라이언트가 초기화되지 않았습니다.")

        try:
            return self._extract_from_dart(rcept_no)
        except Exception as exc:
            raise RuntimeError(f"텍스트 추출 실패: {exc}")

    # ── Private helpers ───────────────────────────────────────────────────────

    def _extract_from_dart(self, rcept_no: str) -> tuple[str, Optional[bytes], Optional[str]]:
        """Download ZIP from DART API and extract PDF text."""
        # Try OpenDartReader's attach_files method
        try:
            files = self._dart.attach_files(rcept_no)
        except AttributeError:
            # older versions don't have attach_files
            files = None

        # If attach_files not available, try direct DART Open API endpoint
        if files is None or (hasattr(files, "empty") and files.empty) or (isinstance(files, dict) and not files):
            return self._direct_download(rcept_no)

        texts: list[str] = []
        raw_bytes: Optional[bytes] = None
        raw_filename: Optional[str] = None
        
        # Define a list of (filename, url) to process
        items_to_process = []
        if isinstance(files, dict):
            # Library returned a dict of {filename: url}
            for fname, url in files.items():
                items_to_process.append((fname, url))
        elif hasattr(files, "iterrows"):
            # Library returned a DataFrame
            for _, row in files.iterrows():
                u = row.get("url") or row.get("file_url")
                fname = row.get("file_name") or row.get("title") or u
                if u:
                    items_to_process.append((fname, u))

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        for fname, url in items_to_process:
            if not url:
                continue
            try:
                resp = requests.get(url, headers=headers, timeout=30)
                resp.raise_for_status()
                
                # Verify that it isn't a 0-byte blocked response
                if len(resp.content) < 100:
                    continue
                    
                text = self._bytes_to_text(resp.content, fname)
                if text:
                    texts.append(text)
                    if not raw_bytes:
                        raw_bytes = resp.content
                        raw_filename = fname
            except Exception:
                continue

        if not texts:
            raise ValueError("다운로드한 첨부파일에서 텍스트를 추출할 수 없습니다.")
        return "\n\n".join(texts), raw_bytes, raw_filename

    def _direct_download(self, rcept_no: str) -> tuple[str, Optional[bytes], Optional[str]]:
        """
        Fall-back: download the ZIP from DART Open API directly.
        https://opendart.fss.or.kr/api/document.xml
        """
        url = "https://opendart.fss.or.kr/api/document.xml"
        params = {"crtfc_key": self.api_key, "rcept_no": rcept_no}
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=60)
            resp.raise_for_status()
            content_type = resp.headers.get("Content-Type", "")
            if "xml" in content_type.lower():
                raise ValueError("DART API XML 에러 (조회 한도 초과 또는 첨부파일 없음).")
            text = self._bytes_to_text(resp.content, "document.zip")
            return text, resp.content, f"{rcept_no}_document.zip"
        except Exception as exc:
            raise RuntimeError(f"Direct download failed: {exc}")


    def _bytes_to_text(self, data: bytes, filename: str) -> str:
        """Extract text from ZIP/PDF bytes based on the filename/extension."""
        texts: list[str] = []
        fname_lower = filename.lower()

        # ── If it is a ZIP, iterate its members ──────────────────────────────
        if self._is_zip(data):
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as zf:
                    for name in zf.namelist():
                        member_bytes = zf.read(name)
                        if name.lower().endswith(".pdf"):
                            texts.append(self._pdf_to_text(member_bytes))
                        elif name.lower().endswith((".html", ".htm")):
                            texts.append(self._html_to_text(member_bytes))
            except Exception:
                pass
        
        # ── Check if the file itself is a PDF or HTML (some URLs omit the extension)
        # Note: DART PDF download links often contain 'pdf' or end in .do but are actually PDFs.
        elif fname_lower.endswith(".pdf") or "pdf" in fname_lower:
            texts.append(self._pdf_to_text(data))
        elif fname_lower.endswith((".html", ".htm")):
            texts.append(self._html_to_text(data))
        elif fname_lower.endswith((".xml", ".xbrl")):
            # Extract plain text from XBRL/XML standard reports
            texts.append(self._html_to_text(data))
        else:
            # Fallback: attempt PDF extraction anyway if the file starts with %PDF
            if data.startswith(b"%PDF"):
                texts.append(self._pdf_to_text(data))
            else:
                # Try generic text extraction for unknown XML/TXT
                try:
                    texts.append(data.decode("utf-8", "ignore"))
                except Exception:
                    pass

        return "\n\n".join(t for t in texts if t.strip())

    @staticmethod
    def _is_zip(data: bytes) -> bool:
        return data[:2] == b"PK"

    @staticmethod
    def _pdf_to_text(pdf_bytes: bytes) -> str:
        if not _PDF_AVAILABLE:
            raise RuntimeError("pdfplumber 미설치 — PDF 텍스트 추출 불가")
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                pages = [p.extract_text() or "" for p in pdf.pages]
                full_text = "\n".join(pages).strip()
                
                # Check for scanned images (very little text extracted despite pages existing)
                if len(pdf.pages) > 2 and len(full_text) < 100:
                    raise ValueError("문서가 스캔본(이미지) 형태여서 텍스트를 추출할 수 없습니다.")
                
                return full_text
        except Exception as exc:
            raise RuntimeError(f"PDF 파싱 오류: {exc}")

    @staticmethod
    def _html_to_text(html_bytes: bytes) -> str:
        """Strip HTML tags and return clean text."""
        try:
            raw = html_bytes.decode("utf-8", errors="replace")
        except Exception:
            raw = str(html_bytes)
        clean = re.sub(r"<[^>]+>", " ", raw)
        clean = re.sub(r"\s+", " ", clean).strip()
        return clean
