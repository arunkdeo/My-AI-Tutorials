"""Console entry point for incremental knowledge-base ingestion."""
import argparse
import logging
import sys

from config import Settings
from logging_setup import setup_logging
from rag_main import RAGRetriever


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Add one PDF, CSV, or TXT file to the LC-RAG FAISS datastore.")
    parser.add_argument("--file-type", required=True, choices=["PDF", "CSV", "TXT", "TEXT"], type=str.upper)
    parser.add_argument("--file-location", required=True, help="Absolute or relative path to the knowledge file.")
    return parser.parse_args()


def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)
    args = parse_args()
    logger.info("Knowledge-store CLI invoked file_type=%s", args.file_type)
    try:
        chunks_added = RAGRetriever(Settings()).add_knowledge_file(args.file_type, args.file_location)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        logger.warning("Knowledge-store CLI update failed: %s", exc)
        print(f"Knowledge-store update failed: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    except ConnectionError as exc:
        logger.exception("Knowledge-store CLI could not reach Ollama at %s", Settings().ollama_base_url)
        print(
            "Knowledge-store update failed: Ollama is not reachable at "
            f"{Settings().ollama_base_url}. Start Ollama ('ollama serve') and verify "
            f"LC_RAG_OLLAMA_BASE_URL. Details were written to logs/lc-rag.log.",
            file=sys.stderr,
        )
        raise SystemExit(3) from exc
    except Exception as exc:
        # Preserve diagnostics in the rotating log while keeping the CLI response concise.
        logger.exception("Unexpected knowledge-store CLI failure")
        print("Knowledge-store update failed unexpectedly. See logs/lc-rag.log for details.", file=sys.stderr)
        raise SystemExit(1) from exc
    logger.info("Knowledge-store CLI update complete chunks=%d", chunks_added)
    print(f"Knowledge-store update complete: added {chunks_added} chunks.")


if __name__ == "__main__":
    main()
