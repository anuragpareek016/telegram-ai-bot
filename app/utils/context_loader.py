from pathlib import Path

_PROFILE_PATH = Path(__file__).resolve().parents[1] / "assets" / "company_profile.txt"


def load_company_context():
    try:
        return _PROFILE_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return "Company info not found."
