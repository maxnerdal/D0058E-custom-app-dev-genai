"""Custom tool definitions for the agents app.

Tools extend agent capabilities beyond pure text generation.
In Task 3.5, you will implement custom tools here.

A tool needs:
- name: identifier for registration
- description: tells the agent when/how to use it (the agent reads this!)
- run(input: str) -> str: executes logic and returns text result
"""

# Course code: the docstring above. Everything below is project code: the
# project's three tools. All are CrewAI BaseTool subclasses. The agent only sees
# name and description (the descriptions are prompts, in Swedish like the data);
# _run is the Python code CrewAI calls with the agent's input text.

import calendar
import json
import re
from datetime import date
from pathlib import Path

import requests
from crewai.tools import BaseTool

# The assignments, extracted from Bemlo into a JSON file. They hold no agreement rules.
UPPDRAG_PATH = Path(__file__).resolve().parent.parent / "data" / "uppdrag.json"
# The RAG app's query endpoint (Lab 2), which searches the framework agreement.
RAG_URL = "http://localhost:8002/api/query"

# Parts of Sweden that are not regions. "Norrland" in the input selects these regions.
LANDSDELAR = {
    "norrland": ["Norrbotten", "Västerbotten", "Jämtland Härjedalen", "Västernorrland", "Gävleborg"],
}


# Searches the assignments by place and period. Only the candidate's wishes are
# matched; the requirements are checked by the other agents.
class UppdragSokTool(BaseTool):
    name: str = "uppdrag_sok"
    # The tool's output becomes the task's final answer as is. The 3B model could
    # not repeat the long list itself (run T1).
    result_as_answer: bool = True
    description: str = (
        "Lista uppdrag (avrop) för legitimerade sjuksköterskor. "
        "Input: kandidatens regioner eller orter, följda av första och sista dag "
        "som kandidaten är tillgänglig, som två datum ÅÅÅÅ-MM-DD."
    )
    # No example input in the description: the model copied examples word for word.

    def _run(self, text: str) -> str:
        uppdrag = json.loads(UPPDRAG_PATH.read_text(encoding="utf-8"))

        # Place filter: every region and town in the data whose first word occurs
        # in the input ("Jämtland" finds "Jämtland Härjedalen"), plus the regions
        # of a named part of Sweden. No place found means no place filter.
        platser = {u["region"] for u in uppdrag} | {u["ort"] for u in uppdrag}
        valda = [p for p in platser if p.split()[0].lower() in text.lower()]
        for landsdel, regioner in LANDSDELAR.items():
            if landsdel in text.lower():
                valda += regioner
        if valda:
            uppdrag = [u for u in uppdrag if u["region"] in valda or u["ort"] in valda]

        # Period filter: keep assignments that overlap the candidate's period.
        # ISO dates compare correctly as strings.
        datum = re.findall(r"\d{4}-\d{2}-\d{2}", text)
        if len(datum) >= 2:
            start, slut = datum[0], datum[1]
            uppdrag = [u for u in uppdrag
                       if u["period"]["start"] <= slut and start <= u["period"]["slut"]]

        if not uppdrag:
            return f"Inga uppdrag matchar: {text}"
        return "\n\n".join(self._format(u) for u in uppdrag)

    # One assignment as short text: place, period, shifts, requirements and documents.
    @staticmethod
    def _format(u: dict) -> str:
        def lista(v):
            return "; ".join(v) if v else "–"

        pass_ = ", ".join(f"{typ} {mangd}" for typ, mangd in u["schema"]["passtyper"].items())
        strikt = "ja" if u["schema"]["strikt_radbaserad"] else "nej"
        return (
            f"{u['id']}: {u['region']}, {u['ort']} – {u['avdelning']}\n"
            f"  Period: {u['period']['start']}–{u['period']['slut']}, {u['timmar_totalt']} h\n"
            f"  Pass: {pass_}. Strikt radbaserad: {strikt}\n"
            f"  Krav: journalsystem {u['krav_journalsystem'] or '–'}; "
            f"erfarenhet {lista(u['krav_erfarenhet'])}; HLR {u['krav_hlr'] or '–'}; "
            f"övrigt {lista(u['krav_ovrigt'])}\n"
            f"  Önskad erfarenhet: {lista(u['onskad_erfarenhet'])}\n"
            f"  Handlingar: {lista(u['handlingar'])}"
        )


# Searches the framework agreement through the RAG app over HTTP, the same way
# as any other client. The agent never sees the vector store, only text.
class RAGQueryTool(BaseTool):
    name: str = "rag_query"
    # The agreement text becomes the task's answer as is, so the model cannot
    # retell it wrongly.
    result_as_answer: bool = True
    description: str = (
        "Sök i avtalet RS 2022-03983 och dess kravspecifikation. "
        "Input: en fråga på svenska som använder avtalets egna ord."
    )

    def _run(self, text: str) -> str:
        # The four most relevant chunks. Only "context" (the chunks) is used, not
        # the RAG app's generated answer. timeout=180 because the local model is slow.
        svar = requests.get(RAG_URL, params={"q": text, "top_k": 4}, timeout=180)
        chunkar = svar.json()["context"]
        # Numbered chunks: [1] ..., [2] ...
        return "\n\n".join(f"[{i}] {c}" for i, c in enumerate(chunkar, 1))


# Counts months and days between dates (for HLR and karens). Registered in
# agents.py but not given to any agent in the final crew: the Konsultchef
# does the date check itself.
class DatumKontrollTool(BaseTool):
    name: str = "datum_kontroll"
    description: str = (
        "Räkna månader och dagar från ett datum till ett eller flera senare datum. "
        "Input: datum i formatet ÅÅÅÅ-MM-DD, utgångsdatumet först, "
        "t.ex. '2026-01-15 2026-12-01 2027-01-04'."
    )

    def _run(self, text: str) -> str:
        datum = [date.fromisoformat(d) for d in re.findall(r"\d{4}-\d{2}-\d{2}", text)]
        if len(datum) < 2:
            return "Ange minst två datum i formatet ÅÅÅÅ-MM-DD, utgångsdatumet först."
        return "\n".join(self._mellan(datum[0], d) for d in datum[1:])

    # Whole months and remaining days between two dates. The month count is
    # reduced by one if the later day of month has not reached the earlier one.
    # monthrange handles months that are shorter than the start day.
    @staticmethod
    def _mellan(d1: date, d2: date) -> str:
        d1, d2 = sorted((d1, d2))
        manader = (d2.year - d1.year) * 12 + (d2.month - d1.month) - (d2.day < d1.day)
        ar, man = divmod(d1.month - 1 + manader, 12)
        ar, man = d1.year + ar, man + 1
        efter_manader = date(ar, man, min(d1.day, calendar.monthrange(ar, man)[1]))
        dagar = (d2 - efter_manader).days
        return (f"{manader} hela månader och {dagar} dagar mellan {d1} och {d2} "
                f"({(d2 - d1).days} dagar totalt).")
