"""File reading and scanning utilities (placeholder)."""
from pathlib import Path


def list_files(root: Path, extensions: list[str]) -> list[Path]:
    """Recursively list files matching given extensions."""
    return [p for ext in extensions for p in root.rglob(f"*{ext}")]
