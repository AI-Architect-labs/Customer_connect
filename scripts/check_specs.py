from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {".git", ".venv", "node_modules", ".next", "__pycache__", ".pytest_cache", ".ruff_cache"}


def main() -> int:
    missing = []
    for folder in ROOT.rglob("*"):
        if not folder.is_dir() or any(part in EXCLUDED for part in folder.parts):
            continue
        meaningful_files = [p for p in folder.iterdir() if p.is_file() and p.name not in {"SPEC.md", "__init__.py"}]
        meaningful_dirs = [p for p in folder.iterdir() if p.is_dir() and p.name not in EXCLUDED]
        if (meaningful_files or meaningful_dirs) and not (folder / "SPEC.md").exists():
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
