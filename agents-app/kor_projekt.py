"""Run the project crew on one needs analysis and save the results.

Usage (from web-based-course/):
    KUNSKAPSBAS=1 python agents-app/kor_projekt.py <needs-analysis.txt> <sequential|hierarchical> <run-folder>

KUNSKAPSBAS=0 runs the Kravkontrollant without rag_query.
"""

import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_ROOT.parent))
sys.path.insert(0, str(APP_ROOT))

from ai.crew import run_crew_pipeline

RESPONSE_FILES = "crew_response_*.txt"


def log(message: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {message}", flush=True)


def main() -> None:
    needs_file, process, run_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    run_dir.mkdir(parents=True, exist_ok=True)

    for f in Path("/tmp").glob(RESPONSE_FILES):
        f.unlink()

    start = time.time()
    result = run_crew_pipeline(
        topic=needs_file.read_text(encoding="utf-8"),
        process_type=process,
        on_progress=log,
    )
    seconds = round(time.time() - start)

    (run_dir / "resultat.json").write_text(
        json.dumps({**result, "sekunder": seconds}, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    (run_dir / "slutsvar.md").write_text(result["result"], encoding="utf-8")

    calls_dir = run_dir / "llm-anrop"
    calls_dir.mkdir(exist_ok=True)
    for f in sorted(Path("/tmp").glob(RESPONSE_FILES)):
        shutil.copy(f, calls_dir)

    log(f"KLAR efter {seconds} s")


if __name__ == "__main__":
    main()
