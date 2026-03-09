"""Extract and convert DOS2 save files using lslib's Divine.exe."""

import os
import subprocess
import tempfile
from pathlib import Path


# Default paths
_DEFAULT_DIVINE = Path.home() / ".local" / "share" / "lslib" / "ExportTool" / "Packed" / "Tools" / "Divine.exe"
_DEFAULT_SAVE_ROOT = (
    Path.home()
    / "Documents"
    / "Larian Studios"
    / "Divinity Original Sin 2 Definitive Edition"
    / "PlayerProfiles"
)


def find_divine() -> Path:
    """Locate Divine.exe."""
    if _DEFAULT_DIVINE.exists():
        return _DEFAULT_DIVINE
    raise FileNotFoundError(
        f"Divine.exe not found at {_DEFAULT_DIVINE}. "
        "Download lslib from https://github.com/Norbyte/lslib/releases"
    )


def find_save_root() -> Path:
    """Locate the DOS2 save directory."""
    if _DEFAULT_SAVE_ROOT.exists():
        return _DEFAULT_SAVE_ROOT
    raise FileNotFoundError(f"DOS2 save directory not found at {_DEFAULT_SAVE_ROOT}")


def list_saves() -> list[dict]:
    """List all available saves, sorted by most recent first.

    Returns list of dicts with 'name', 'path', 'modified' keys.
    """
    save_root = find_save_root()
    saves = []
    for profile_dir in save_root.iterdir():
        if not profile_dir.is_dir():
            continue
        story_dir = profile_dir / "Savegames" / "Story"
        if not story_dir.exists():
            continue
        for save_dir in story_dir.iterdir():
            if not save_dir.is_dir():
                continue
            lsv_files = list(save_dir.glob("*.lsv"))
            if lsv_files:
                lsv = lsv_files[0]
                saves.append({
                    "name": save_dir.name,
                    "path": lsv,
                    "modified": lsv.stat().st_mtime,
                    "size": lsv.stat().st_size,
                    "profile": profile_dir.name,
                })
    saves.sort(key=lambda s: s["modified"], reverse=True)
    return saves


def find_save(name: str | None = None) -> Path:
    """Find a save file by name, or return the most recent."""
    saves = list_saves()
    if not saves:
        raise FileNotFoundError("No DOS2 save files found")
    if name is None:
        return saves[0]["path"]
    # Case-insensitive match
    name_lower = name.lower()
    for save in saves:
        if save["name"].lower() == name_lower:
            return save["path"]
    # Partial match
    for save in saves:
        if name_lower in save["name"].lower():
            return save["path"]
    raise FileNotFoundError(f"Save '{name}' not found. Available: {[s['name'] for s in saves[:10]]}")


def extract_save(lsv_path: Path, output_dir: Path | None = None) -> Path:
    """Extract an .lsv save file and convert .lsf to .lsx.

    Returns path to the output directory containing .lsx files.
    """
    divine = find_divine()
    if output_dir is None:
        output_dir = Path(tempfile.mkdtemp(prefix="dos2_"))

    extract_dir = output_dir / "extracted"
    xml_dir = output_dir / "xml"
    extract_dir.mkdir(parents=True, exist_ok=True)
    xml_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Extract the .lsv package
    result = subprocess.run(
        [
            str(divine),
            "--action", "extract-package",
            "--game", "dos2de",
            "--source", str(lsv_path),
            "--destination", str(extract_dir),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to extract save: {result.stderr}")

    # Step 2: Convert .lsf files to .lsx (XML)
    result = subprocess.run(
        [
            str(divine),
            "--action", "convert-resources",
            "--game", "dos2de",
            "--source", str(extract_dir),
            "--destination", str(xml_dir),
            "--input-format", "lsf",
            "--output-format", "lsx",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to convert resources: {result.stderr}")

    return xml_dir
