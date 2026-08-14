# 📋 log-to-llm

> **Extract & redact PII & secrets from system logs for AI analysis.**

`log-to-llm` streams large log files, redacting emails, IP addresses, and API keys, and outputs matching error contexts into clean Markdown prompts.

## 🚀 Usage

```bash
pip install -e .
log-to-llm /var/log/app.log -k ERROR CRITICAL -o summary.md
```

## 📜 License
MIT License
