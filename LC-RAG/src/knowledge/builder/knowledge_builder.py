from pathlib import Path
from typing import Any
import logging
from langchain_community.document_loaders import CSVLoader, PyPDFLoader, TextLoader

logger = logging.getLogger(__name__)


def _load_files(directory: Path, suffix: str, loader_type: type) -> list[Any]:
    if not directory.exists():
        logger.warning("Knowledge directory does not exist: %s", directory)
        return []
    documents: list[Any] = []
    for file_path in directory.rglob(f"*{suffix}"):
        try:
            loaded = loader_type(str(file_path)).load()
            for document in loaded:
                document.metadata["source"] = str(file_path)
                document.metadata["file_name"] = file_path.name
            documents.extend(loaded)
        except Exception:
            logger.exception("Failed to load knowledge file: %s", file_path)
    logger.info("Loaded %d documents from %s", len(documents), directory)
    return documents


def load_pdf_knowledge(pdf_dir: str | Path) -> list[Any]:
    return _load_files(Path(pdf_dir), ".pdf", PyPDFLoader)


def load_text_knowledge(knowledge_path: str | Path) -> list[Any]:
    return _load_files(Path(knowledge_path), ".txt", TextLoader)


def load_knowledge_file(file_path: str | Path, file_type: str) -> list[Any]:
    """Load one explicitly selected file for incremental ingestion."""
    path = Path(file_path).expanduser().resolve()
    normalized_type = file_type.upper()
    loaders: dict[str, tuple[str, type]] = {
        "PDF": (".pdf", PyPDFLoader),
        "CSV": (".csv", CSVLoader),
        "TXT": (".txt", TextLoader),
        "TEXT": (".txt", TextLoader),
    }
    if normalized_type not in loaders:
        raise ValueError("Unsupported file type. Use PDF, CSV, or TXT.")
    suffix, loader_type = loaders[normalized_type]
    if not path.is_file():
        raise FileNotFoundError(f"Knowledge file was not found: {path}")
    if path.suffix.lower() != suffix:
        raise ValueError(f"file-type {normalized_type} requires a {suffix} file.")
    try:
        documents = loader_type(str(path)).load()
    except Exception as exc:
        raise ValueError(f"Could not load {path.name}: {exc}") from exc
    for document in documents:
        document.metadata["source"] = str(path)
        document.metadata["file_name"] = path.name
    logger.info("Loaded %d documents from %s", len(documents), path)
    return documents
