"""Custom tool definitions for the agents app.

Tools extend agent capabilities beyond pure text generation.
In Task 3.5, you will implement custom tools here.

A tool needs:
- name: identifier for registration
- description: tells the agent when/how to use it (the agent reads this!)
- run(input: str) -> str: executes logic and returns text result
"""

import calendar
import json
import re
from datetime import date
from pathlib import Path

import requests
from crewai.tools import BaseTool

UPPDRAG_PATH = Path(__file__).resolve().parent.parent / "data" / "uppdrag.json"
RAG_URL = "http://localhost:8002/api/query"

LANDSDELAR = {
    "norrland": ["Norrbotten", "Västerbotten", "Jämtland Härjedalen", "Västernorrland", "Gävleborg"],
}


class UppdragSokTool(BaseTool):
    name: str = "uppdrag_sok"
    result_as_answer: bool = True
    description: str = (
        "Lista uppdrag (avrop) för legitimerade sjuksköterskor. "
        "Input: regioner eller orter och kandidatens tillgängliga period som två datum "
        "ÅÅÅÅ-MM-DD, t.ex. 'Norrland 2026-11-30 2027-02-28'."
    )

    def _run(self, text: str) -> str:
        uppdrag = json.loads(UPPDRAG_PATH.read_text(encoding="utf-8"))

        platser = {u["region"] for u in uppdrag} | {u["ort"] for u in uppdrag}
        valda = [p for p in platser if p.split()[0].lower() in text.lower()]
        for landsdel, regioner in LANDSDELAR.items():
            if landsdel in text.lower():
                valda += regioner
        if valda:
            uppdrag = [u for u in uppdrag if u["region"] in valda or u["ort"] in valda]

        datum = re.findall(r"\d{4}-\d{2}-\d{2}", text)
        if len(datum) >= 2:
            start, slut = datum[0], datum[1]
            uppdrag = [u for u in uppdrag
                       if u["period"]["start"] <= slut and start <= u["period"]["slut"]]

        if not uppdrag:
            return f"Inga uppdrag matchar: {text}"
        return "\n\n".join(self._format(u) for u in uppdrag)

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


class RAGQueryTool(BaseTool):
    name: str = "rag_query"
    description: str = (
        "Sök i avtalet RS 2022-03983 och dess kravspecifikation. "
        "Input: en konkret fråga på svenska, t.ex. "
        "'Hur lång uppsägningstid gäller för konsulten?'."
    )

    def _run(self, text: str) -> str:
        svar = requests.get(RAG_URL, params={"q": text, "top_k": 8}, timeout=180)
        chunkar = svar.json()["context"]
        return "\n\n".join(f"[{i}] {c}" for i, c in enumerate(chunkar, 1))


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
