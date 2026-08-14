import re
from pathlib import Path
from typing import Generator, List, Tuple

EMAIL_REGEX = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')
IP_REGEX = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
KEY_REGEX = re.compile(r'(?:sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16})', re.IGNORECASE)

class LogProcessor:
    @staticmethod
    def sanitize_log_line(line: str) -> str:
        """Sanitize email, IP addresses, and API keys from a single log line."""
        sanitized = line
        sanitized = KEY_REGEX.sub("[REDACTED_API_KEY]", sanitized)
        sanitized = EMAIL_REGEX.sub("[REDACTED_EMAIL]", sanitized)
        sanitized = IP_REGEX.sub("[REDACTED_IP]", sanitized)
        return sanitized

    @classmethod
    def process_log_file(cls, file_path: Path, keywords: List[str] = None, context_lines: int = 2) -> Generator[str, None, None]:
        """Stream log file to extract errors with context lines while redacting sensitive PII."""
        if not keywords:
            keywords = ["ERROR", "FATAL", "CRITICAL", "Exception"]

        resolved_path = file_path.resolve()
        if not resolved_path.exists():
            raise FileNotFoundError(f"Log file not found: {resolved_path}")

        buffer: List[str] = []
        matching = False
        remaining_context = 0

        with open(resolved_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                clean_line = cls.sanitize_log_line(line.rstrip())
                
                # Check for error keyword match
                is_match = any(kw in clean_line for kw in keywords)
                
                if is_match:
                    matching = True
                    remaining_context = context_lines
                    yield f"--- Log Match ---"
                    yield clean_line
                elif matching and remaining_context > 0:
                    yield clean_line
                    remaining_context -= 1
                    if remaining_context == 0:
                        matching = False
