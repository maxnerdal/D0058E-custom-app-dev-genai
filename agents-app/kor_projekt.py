"""Run the project crew on one needs analysis and save the results.

Project code (new file). Does the same as the agents app's web interface
(calls run_crew_pipeline), but from the terminal, and saves each run in a
folder of its own.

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

# Add web-based-course/ (for shared/) and agents-app/ (for ai/ and config) to
# Python's search path, so that the import below finds the course modules.
# Same lines as the course's run.py.
APP_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_ROOT.parent))
sys.path.insert(0, str(APP_ROOT))

# The course function that builds the crew (agents, tasks, tools, process) and runs it.
from ai.crew import run_crew_pipeline

# The course's crew.py saves every LLM response as /tmp/crew_response_<no>_<agent>_<time>.txt.
RESPONSE_FILES = "crew_response_*.txt"


def log(message: str) -> None:
    """Print a message with the time. flush=True prints at once, without buffering."""
    print(f"[{datetime.now():%H:%M:%S}] {message}", flush=True)


def main() -> None:
    # The arguments: the needs analysis text file, the process type and the run folder.
    needs_file, process, run_dir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    run_dir.mkdir(parents=True, exist_ok=True)

    # Delete response files from the previous run, so they are not copied with this one.
    for f in Path("/tmp").glob(RESPONSE_FILES):
        f.unlink()

    # Run the crew and time it. The needs analysis is passed as "topic", the
    # course's name for the input. on_progress=log adds the time to the status messages.
    start = time.time()
    result = run_crew_pipeline(
        topic=needs_file.read_text(encoding="utf-8"),
        process_type=process,
        on_progress=log,
    )
    seconds = round(time.time() - start)

    # resultat.json: final answer, every task's output, token usage and run time.
    # ensure_ascii=False keeps å, ä, ö. default=str turns objects JSON cannot store into text.
    (run_dir / "resultat.json").write_text(
        json.dumps({**result, "sekunder": seconds}, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    # slutsvar.md: only the crew's final answer, the one compared with the facit.
    (run_dir / "slutsvar.md").write_text(result["result"], encoding="utf-8")

    # Copy all LLM responses from /tmp to the run folder, in number order.
    calls_dir = run_dir / "llm-anrop"
    calls_dir.mkdir(exist_ok=True)
    for f in sorted(Path("/tmp").glob(RESPONSE_FILES)):
        shutil.copy(f, calls_dir)

    log(f"KLAR efter {seconds} s")


# Run main() only when the file is started directly, not when it is imported.
if __name__ == "__main__":
    main()
