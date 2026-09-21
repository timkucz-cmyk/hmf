#!/usr/bin/env python3
"""
inject_pool.py — Spielt einen Fragenpool (JSON-Datei) in index.html ein.

Jedes Trainingsprogramm hat in index.html einen eigenen Datenblock:
    <script type="application/json" id="q-data">          Basale Kompetenzen
    <script type="application/json" id="q-data-potenz">   Potenzgesetze

BEISPIELE:
    python inject_pool.py pool_potenzgesetze.json --id q-data-potenz
    python inject_pool.py pool_potenzgesetze.json --id q-data-potenz --check

Optionen:
    --id      ID des Ziel-Script-Blocks (Standard: q-data-potenz)
    --output  Pfad zu index.html (Standard: index.html neben diesem Skript)
    --check   Nur pruefen und Statistik ausgeben, nichts schreiben
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REQUIRED = {"competency", "competency_class", "unit", "afb", "question",
            "figure", "options", "answer", "distractor", "id"}


def validate(pool):
    """Gibt eine Liste von Problemen zurueck (leer = alles in Ordnung)."""
    problems = []
    seen = set()
    for i, q in enumerate(pool):
        wo = f"Frage {i + 1} ({q.get('id', 'ohne ID')})"
        missing = REQUIRED - set(q)
        if missing:
            problems.append(f"{wo}: fehlende Felder {sorted(missing)}")
            continue
        if q["id"] in seen:
            problems.append(f"{wo}: doppelte ID")
        seen.add(q["id"])
        if set(q["options"]) != set("ABCD"):
            problems.append(f"{wo}: Optionen sind nicht genau A-D")
        if q["answer"] not in "ABCD":
            problems.append(f"{wo}: answer '{q['answer']}' ist kein Buchstabe A-D")
        texts = [q["question"], q["distractor"]] + list(q["options"].values())
        if any(t.count("$") % 2 for t in texts):
            problems.append(f"{wo}: ungerade Anzahl '$' (LaTeX unvollstaendig)")
    return problems


def stats(pool):
    print(f"  Fragen:        {len(pool)}")
    diffs = Counter(q.get("difficulty") for q in pool if q.get("difficulty"))
    if diffs:
        print(f"  Schwierigkeit: {dict(diffs)}")
    print(f"  AFB:           {dict(sorted(Counter(q['afb'] for q in pool).items()))}")
    print(f"  Antworten:     {dict(sorted(Counter(q['answer'] for q in pool).items()))}")
    print(f"  Kompetenzen:   {len({q['competency'] for q in pool})}")
    print(f"  Mit Abbildung: {sum(1 for q in pool if q.get('figure'))}")


def main():
    p = argparse.ArgumentParser(description="Fragenpool in index.html einspielen")
    p.add_argument("pool", help="JSON-Datei mit den Fragen")
    p.add_argument("--id", default="q-data-potenz", help="ID des Script-Blocks")
    p.add_argument("--output", default=None, help="Pfad zu index.html")
    p.add_argument("--check", action="store_true", help="nur pruefen, nicht schreiben")
    args = p.parse_args()

    pool_path = Path(args.pool)
    html_path = Path(args.output) if args.output else Path(__file__).parent / "index.html"

    pool = json.loads(pool_path.read_text(encoding="utf-8"))
    print(f"Pool: {pool_path.name}")
    stats(pool)

    problems = validate(pool)
    if problems:
        print("\nPROBLEME:")
        for pr in problems:
            print("  -", pr)
        sys.exit(1)

    if args.check:
        print("\nPruefung bestanden (nichts geschrieben).")
        return

    html = html_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r'(<script type="application/json" id="' + re.escape(args.id) + r'">)(.*?)(</script>)',
        re.DOTALL,
    )
    if not pattern.search(html):
        print(f"Fehler: Kein Script-Block mit id=\"{args.id}\" in {html_path.name} gefunden.")
        sys.exit(1)

    body = "\n" + json.dumps(pool, ensure_ascii=False, indent=2) + "\n"
    # Funktions-Replacement: Backslashes aus dem JSON bleiben unveraendert
    html = pattern.sub(lambda m: m.group(1) + body + m.group(3), html, count=1)

    with open(html_path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(html)
    print(f"\n{len(pool)} Fragen in {html_path.name} (id=\"{args.id}\") eingespielt.")


if __name__ == "__main__":
    main()
