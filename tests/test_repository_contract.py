from pathlib import Path


def test_root_contract_files_exist():
    root = Path(__file__).resolve().parents[1]
    for name in ["requirements.txt", "DEPENDENCIES.md", "README.md", "SPEC.md"]:
        assert (root / name).exists(), f"missing {name}"
