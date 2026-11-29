"""Downloads the owner-voice model named in settings.toml and checks it.
Used by the Dockerfile at build time, and once by hand for local dev:
    python fetch_model.py
"""

import hashlib
import tomllib
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    v = tomllib.loads((HERE / "settings.toml").read_text(encoding="utf-8"))["voice"]
    path = HERE / v["model"]
    if not (path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == v["model_sha256"]):
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(v["model_url"], path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != v["model_sha256"]:
        path.unlink()
        raise SystemExit(f"{path.name}: checksum {digest} does not match settings.toml")
    print(f"{path.name}: ok")


if __name__ == "__main__":
    main()
