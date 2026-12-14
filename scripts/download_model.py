#!/usr/bin/env python3
"""Download the versioned MediaPipe face model; verify before atomic installation."""
import hashlib
import os
from pathlib import Path
import tempfile
import urllib.error
import urllib.request

URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
SHA256 = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"
MAX_BYTES = 16 * 1024 * 1024


def main() -> None:
    if not URL.startswith("https://"):
        raise SystemExit("Refusing to download model over non-HTTPS URL")
    destination = Path(__file__).resolve().parents[1] / "app" / "src" / "vision" / "assets" / "face_landmarker.task"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file() and hashlib.sha256(destination.read_bytes()).hexdigest() == SHA256:
        print(f"Already installed {destination}\nMODEL_SHA256={SHA256}")
        return
    try:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read(MAX_BYTES + 1)
    except (urllib.error.URLError, OSError) as exc:
        raise SystemExit(f"Failed to download model: {exc}") from exc
    if len(data) > MAX_BYTES:
        raise SystemExit(f"Model exceeds {MAX_BYTES} byte limit; nothing installed")
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("Model checksum mismatch; nothing installed")
    fd, tmp_name = tempfile.mkstemp(dir=destination.parent, prefix=".face_landmarker.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        tmp_path.replace(destination)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    print(f"Installed {destination}\nMODEL_SHA256={SHA256}")


if __name__ == "__main__":
    main()
