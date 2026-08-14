import unittest
import tempfile
from pathlib import Path
import shutil
from log_to_llm.log_processor import LogProcessor

class TestLogProcessor(unittest.TestCase):
    def test_pii_sanitization(self):
        dummy_sk = "sk-" + "a" * 32
        line = f"2026-08-14 ERROR user admin@example.com from 192.168.1.10 leaked {dummy_sk}"
        sanitized = LogProcessor.sanitize_log_line(line)
        self.assertNotIn("admin@example.com", sanitized)
        self.assertNotIn("192.168.1.10", sanitized)
        self.assertNotIn(dummy_sk, sanitized)
        self.assertIn("[REDACTED_EMAIL]", sanitized)
        self.assertIn("[REDACTED_IP]", sanitized)
        self.assertIn("[REDACTED_API_KEY]", sanitized)

    def test_log_extraction(self):
        temp_dir = tempfile.mkdtemp()
        try:
            log_file = Path(temp_dir) / "app.log"
            log_file.write_text("INFO Normal line\nERROR Failed to connect user user@test.com\nINFO Context line\n", encoding="utf-8")
            
            output = list(LogProcessor.process_log_file(log_file, keywords=["ERROR"], context_lines=1))
            full_out = "\n".join(output)
            
            self.assertIn("--- Log Match ---", full_out)
            self.assertIn("[REDACTED_EMAIL]", full_out)
            self.assertIn("Context line", full_out)
        finally:
            shutil.rmtree(temp_dir)

if __name__ == "__main__":
    unittest.main()
