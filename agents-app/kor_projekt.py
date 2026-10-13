"""Kör projektets crew på en behovsanalys och sparar resultatet.

Gör samma sak som agents-appens webbgränssnitt (anropar run_crew_pipeline),
men från terminalen, så att varje körning sparas i en egen mapp.

Användning (från web-based-course/):
    KUNSKAPSBAS=1 python agents-app/kor_projekt.py <behovsanalys.txt> <sequential|hierarchical> <körmapp>

KUNSKAPSBAS=0 kör Kravkontrollanten utan rag_query.
"""

import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

# Lägg till web-based-course/ (för shared/) och agents-app/ (för ai/ och config)
# i Pythons sökväg, så att importen nedan hittar kursens moduler.
APP_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_ROOT.parent))
sys.path.insert(0, str(APP_ROOT))

# Kursens funktion som bygger crewet (agenter, tasks, verktyg, processläge) och kör det.
from ai.crew import run_crew_pipeline

# Kursens crew.py sparar varje LLM-svar som /tmp/crew_response_<nr>_<agent>_<tid>.txt.
RESPONSE_FILES = "crew_response_*.txt"


def log(message: str) -> None:
    """Skriv ut ett meddelande med klockslag. flush=True skriver ut direkt, utan buffert."""
    print(f"[{datetime.now():%H:%M:%S}] {message}", flush=True)


def main() -> None:
    # Argumenten: behovsanalysens textfil, processläge och körmapp.
    needs_file, process, run_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    run_dir.mkdir(parents=True, exist_ok=True)

    # Radera svarsfiler från förra körningen, så att de inte följer med i den här.
    for f in Path("/tmp").glob(RESPONSE_FILES):
        f.unlink()

    # Kör crewet och mät tiden. Behovsanalysen skickas in som "topic",
    # kursens namn på indata. on_progress=log ger statusmeddelandena klockslag.
    start = time.time()
    result = run_crew_pipeline(
        topic=needs_file.read_text(encoding="utf-8"),
        process_type=process,
        on_progress=log,
    )
    seconds = round(time.time() - start)

    # resultat.json: slutsvar, varje tasks svar, tokenanvändning och körtid.
    # ensure_ascii=False behåller å, ä, ö. default=str gör om objekt som JSON inte kan spara.
    (run_dir / "resultat.json").write_text(
        json.dumps({**result, "sekunder": seconds}, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    # slutsvar.md: bara crewets sista svar, det som jämförs mot facit.
    (run_dir / "slutsvar.md").write_text(result["result"], encoding="utf-8")

    # Kopiera alla LLM-svar från /tmp till körmappen, i nummerordning.
    calls_dir = run_dir / "llm-anrop"
    calls_dir.mkdir(exist_ok=True)
    for f in sorted(Path("/tmp").glob(RESPONSE_FILES)):
        shutil.copy(f, calls_dir)

    log(f"KLAR efter {seconds} s")


# Kör main() bara när filen startas direkt, inte när den importeras.
if __name__ == "__main__":
    main()
