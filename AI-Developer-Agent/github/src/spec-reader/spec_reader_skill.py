#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path


def read_spec_file(file_path: str) -> str:
    """
    Reads the content of a specification file.

    Args:
        file_path (str): The path to the specification file.

    Returns:
        str: The content of the specification file.
    """
    path = Path(file_path)

    if not path.is_absolute():
        workspace_root = Path(__file__).resolve().parents[3]
        path = (workspace_root / path).resolve()

    if not path.exists():
        raise FileNotFoundError(f"The file {file_path} does not exist.")

    if not path.is_file():
        raise ValueError(f"The path {file_path} is not a regular file.")

    return path.read_text(encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="spec_reader_skill.py",
        description="Read a specification file.",
    )
    parser.add_argument("file_path", help="The path to the specification file.")
    args = parser.parse_args()

    try:
        content = read_spec_file(args.file_path)
        print(content)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
