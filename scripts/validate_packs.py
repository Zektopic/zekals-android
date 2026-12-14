#!/usr/bin/env python3
"""Validate bundled language assets without requiring Android or network access."""
import json
from pathlib import Path
import re


def check(condition: bool, message: object) -> None:
    if not condition:
        raise SystemExit(f"Validation failed: {message}")


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "app/src/main/assets/languages"
    reference = json.loads((root / "en.json").read_text(encoding="utf-8"))
    # Words that are legitimately spelled the same as English in a given language.
    same_as_english = {"fr": {"standard"}, "it": {"standard"}}
    files = sorted(root.glob("*.json"))
    check(bool(files), f"No language packs found in {root}")
    for file in files:
        check(file.stat().st_size <= 65536, f"{file.name}: exceeds 65536 bytes")
        pack = json.loads(file.read_text(encoding="utf-8"))
        check(pack["schemaVersion"] == 1 and bool(re.fullmatch(r"[a-z]{2,3}(-[A-Za-z0-9]+)*", pack["code"])), file)
        check(file.name == pack["code"] + ".json", file)
        check(pack["direction"] in ("ltr", "rtl"), file)
        check(pack["speech"]["locale"] == pack["locale"], file)
        check(set(reference["ui"]) <= set(pack["ui"]), file)
        check(all(isinstance(value, str) and value.strip() and len(value) <= 500 for value in pack["ui"].values()), file)
        for key, english in reference["ui"].items():
            for placeholder in re.findall(r"\{[a-z]+\}", english):
                check(placeholder in pack["ui"][key], f"{file.name}: {key} lost {placeholder}")
        if pack["code"] != "en":
            untranslated = sorted(
                key for key, english in reference["ui"].items()
                if pack["ui"][key] == english and key not in same_as_english.get(pack["code"], set())
            )
            check(not untranslated, f"{file.name}: untranslated UI strings {untranslated}")
        check(
            1 <= len(pack["phrases"]) <= 24 and all(isinstance(value, str) and 0 < len(value) <= 200 for value in pack["phrases"]),
            file,
        )
        pages = [sum(pack["keyboard"], [])] + pack["keyboardPages"]
        check(1 <= len(pages) <= 11, file)
        check(
            all(0 < len(page) <= 160 and all(isinstance(key, str) and 0 < len(key) <= 16 for key in page) for page in pages),
            file,
        )
    print("Validated", len(files), "language packs")


if __name__ == "__main__":
    main()
