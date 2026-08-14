import argparse
import sys
from pathlib import Path
from .log_processor import LogProcessor

def main():
    parser = argparse.ArgumentParser(
        description="log-to-llm: Stream & extract PII-sanitized error logs for LLM processing."
    )
    parser.add_argument("logfile", help="Path to system log file")
    parser.add_argument("-k", "--keywords", nargs="+", default=["ERROR", "FATAL", "Exception"], help="Keywords to extract")
    parser.add_argument("-o", "--output", help="Output Markdown file path (default: stdout)")
    args = parser.parse_args()

    log_path = Path(args.logfile).resolve()
    try:
        lines = list(LogProcessor.process_log_file(log_path, keywords=args.keywords))
        result = "\n".join(lines)

        if args.output:
            out_path = Path(args.output).resolve()
            out_path.write_text(result, encoding="utf-8")
            print(f"Extracted log summary saved to: {out_path}")
        else:
            print(result)
    except Exception as e:
        print(f"Error processing log file: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
