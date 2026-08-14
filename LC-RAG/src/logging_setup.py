"""Centralized, path-safe logging configuration."""
import logging
import logging.config
from pathlib import Path

import yaml

from config import PROJECT_ROOT


def setup_logging() -> None:
    """Load YAML logging once and create configured log-file parent directories."""
    config_path = PROJECT_ROOT / "config" / "logging_config.yaml"
    if not config_path.is_file():
        logging.basicConfig(level=logging.INFO)
        logging.getLogger(__name__).warning("Logging config not found at %s; using console logging", config_path)
        return

    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    for handler in config.get("handlers", {}).values():
        filename = handler.get("filename")
        if filename:
            resolved = Path(filename)
            if not resolved.is_absolute():
                resolved = PROJECT_ROOT / resolved
            resolved.parent.mkdir(parents=True, exist_ok=True)
            handler["filename"] = str(resolved)
    logging.config.dictConfig(config)
    logging.getLogger(__name__).info("Logging configured from %s", config_path)
