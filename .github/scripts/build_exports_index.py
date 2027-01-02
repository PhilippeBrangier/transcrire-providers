#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Valide les profils d'export de transcrire-addons et reconstruit exports/index.json.

Usage :
  python3 .github/scripts/build_exports_index.py           # valide et met à jour index.json
  python3 .github/scripts/build_exports_index.py --check   # valide et vérifie que index.json est à jour
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPORTS = ROOT / "exports"
INDEX = EXPORTS / "index.json"
ID_RE = re.compile(r"^[a-z0-9_]+$")

REQUIRED_STR = ("id", "nom", "version_gedcom", "encodage", "fin_ligne", "notes", "medias", "dossier_medias", "extensions")
REQUIRED_BOOL = ("bom", "conc", "tag_schema")
ENUMS = {
    "version_gedcom": {"5.5", "5.5.1", "7.0"},
    "fin_ligne": {"CRLF", "LF"},
    "notes": {"separate", "concat"},
    "medias": {"liens", "copier", "gedzip"},
    "extensions": {"conserver", "retirer"},
    "encodage": {"UTF-8", "UTF8", "ANSI", "WINDOWS-1252", "CP1252", "ANSEL", "UTF-16", "UNICODE", "UTF-16BE", "UTF-16LE", "ASCII", "LATIN1", "ISO-8859-1"},
}


def validate_profile(path: Path, data: dict) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED_STR:
        if not isinstance(data.get(key), str) or not data[key].strip():
            errors.append(f"champ texte obligatoire manquant : {key}")
    for key in REQUIRED_BOOL:
        if not isinstance(data.get(key), bool):
            errors.append(f"champ booléen obligatoire manquant : {key}")
    for key, allowed in ENUMS.items():
        value = data.get(key)
        if isinstance(value, str) and value not in allowed:
            errors.append(f"valeur invalide pour {key} : {value!r}")
    pid = data.get("id")
    if isinstance(pid, str):
        if not ID_RE.match(pid):
            errors.append(f"id invalide (attendu [a-z0-9_]+) : {pid!r}")
        if pid != path.stem:
            errors.append(f"id {pid!r} différent du nom de fichier {path.name!r}")
    version = data.get("version_profil", 1)
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        errors.append(f"version_profil invalide : {version!r}")
    icon = data.get("icon", "")
    if not isinstance(icon, str):
        errors.append("icon doit être une chaîne")
    elif icon:
        icon_rel = icon.replace("\\", "/")
        if icon_rel.startswith("/") or ".." in icon_rel.split("/"):
            errors.append(f"chemin d'icône invalide : {icon!r}")
        elif Path(icon_rel).suffix.lower() not in {".svg", ".png", ".jpg", ".jpeg", ".webp"}:
            errors.append(f"extension d'icône non prise en charge : {icon!r}")
        elif not (EXPORTS / icon_rel).is_file():
            errors.append(f"icône introuvable : {icon!r}")
    return errors


def build_index() -> tuple[dict, list[str]]:
    errors: list[str] = []
    profiles: list[dict] = []
    seen: set[str] = set()
    for path in sorted(EXPORTS.glob("*.json")):
        if path.name == "index.json":
            continue
        try:
            raw = path.read_bytes()
            data = json.loads(raw.decode("utf-8-sig"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{path.name} : JSON illisible ({exc})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.name} : objet JSON attendu")
            continue
        errs = validate_profile(path, data)
        if errs:
            errors.extend(f"{path.name} : {e}" for e in errs)
            continue
        pid = data["id"]
        if pid in seen:
            errors.append(f"{path.name} : id en double {pid!r}")
            continue
        seen.add(pid)
        profiles.append({
            "id": pid,
            "nom": data["nom"],
            "groupe": data.get("groupe", ""),
            "description": data.get("description", ""),
            "version": int(data.get("version_profil", 1)),
            "auteur": data.get("auteur", ""),
            "fichier": path.name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "reference": data.get("reference", ""),
            "teste_avec": data.get("teste_avec", ""),
            "date_maj": data.get("date_maj", ""),
            "icon": data.get("icon", ""),
        })
    profiles.sort(key=lambda p: p["id"])
    old_updated = ""
    if INDEX.exists():
        try:
            old_updated = json.loads(INDEX.read_text(encoding="utf-8")).get("updated_at", "")
        except Exception:  # noqa: BLE001
            pass
    old_profiles = None
    if INDEX.exists():
        try:
            old_profiles = json.loads(INDEX.read_text(encoding="utf-8")).get("profiles")
        except Exception:  # noqa: BLE001
            pass
    updated = old_updated if old_profiles == profiles and old_updated else dt.date.today().isoformat()
    index = {"schema": 1, "updated_at": updated, "profiles": profiles}
    return index, errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="vérifie sans modifier index.json")
    args = parser.parse_args()
    if not EXPORTS.is_dir():
        print(f"Dossier exports introuvable : {EXPORTS}", file=sys.stderr)
        return 2
    index, errors = build_index()
    if errors:
        print("Profils invalides :", file=sys.stderr)
        for err in errors:
            print("  - " + err, file=sys.stderr)
        return 1
    content = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        current = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
        current_data = json.loads(current) if current else {}
        if current_data.get("profiles") != index["profiles"] or current_data.get("schema") != 1:
            print("exports/index.json n'est pas à jour. Exécutez :", file=sys.stderr)
            print("  python3 .github/scripts/build_exports_index.py", file=sys.stderr)
            return 1
        print(f"OK : {len(index['profiles'])} profil(s) valide(s), index à jour.")
        return 0
    INDEX.write_text(content, encoding="utf-8", newline="\n")
    print(f"index.json écrit : {len(index['profiles'])} profil(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
