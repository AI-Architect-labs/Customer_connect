import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".venv", "node_modules", ".next", "__pycache__", ".pytest_cache", ".ruff_cache",
            ".superpowers", "test-results", "playwright-report", ".swc"}


def main() -> int:
    missing = []
    for directory, subdirs, files in os.walk(ROOT):
        folder = Path(directory)
        subdirs[:] = [name for name in subdirs if name not in EXCLUDED]
        if folder == ROOT / "data" / "uploads":
            subdirs.clear()  # Runtime media are business data, not code folders.
        meaningful_files = set(files) - {"SPEC.md", "__init__.py"}
        if (meaningful_files or subdirs) and "SPEC.md" not in files:
            missing.append(folder.relative_to(ROOT))
    if missing:
        print("Folders missing SPEC.md:")
        for item in missing:
            print(f" - {item}")
        return 1
    print("All meaningful folders have SPEC.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
