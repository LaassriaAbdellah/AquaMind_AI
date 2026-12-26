"""V10-03: question -> intent -> validated tool -> consistency check -> sourced answer.

Deterministic mode: rules choose the tool and templates write the answer. No language model
is used, so phrasing outside the rules is not understood.
"""

import json
import os
import re
from typing import TypedDict

os.environ["LANGSMITH_TRACING"] = "false"  # never send traces outside this computer
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langgraph.graph import END, START, StateGraph  # noqa: E402

from aquamind.agent import tools  # noqa: E402
from aquamind.agent.retrieval import tokens  # noqa: E402
from aquamind.config import PROJECT_ROOT  # noqa: E402

MODE = "règles déterministes, sans modèle de langage"
MONTHS = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout",
          "septembre", "octobre", "novembre", "decembre"]
EXCERPT = 300  # short extracts only (external publications)


class State(TypedDict, total=False):
    question: str
    tool: str | None
    arguments: dict
    result: dict
    outcome: str  # answered, abstained or refused
    answer: str
    sources: list


def find_month(words):
    text = " ".join(words)
    if match := re.search(r"\b((?:19|20)\d\d) (0[1-9]|1[0-2])\b", text):
        return f"{match[1]}-{match[2]}"
    if match := re.search(r"\b(0[1-9]|1[0-2]) ((?:19|20)\d\d)\b", text):
        return f"{match[2]}-{match[1]}"
    for number, name in enumerate(MONTHS, 1):
        if match := re.search(rf"\b{name} ((?:19|20)\d\d)\b", text):
            return f"{match[1]}-{number:02d}"
    return None


def route(state):
    """Only the user's question chooses a tool; document text never does."""
    question = state["question"]
    words = tokens(question)
    said = set(words)

    def refuse(reason):
        return {"tool": None, "outcome": "refused", "answer": reason, "sources": []}

    if said & {"ouvre", "ouvrir", "ferme", "fermer", "vanne", "vannes", "lacher", "pompe"}:
        return refuse("Je ne pilote aucun ouvrage. Ce prototype ne fait que lire et simuler.")
    if said & {"barrage", "barrages"} and said & {"prevois", "prevoir", "prevision", "predis"}:
        return refuse("Les réserves des barrages ne sont pas prévues : quatre mois de données "
                      "ne le permettent pas.")
    if said & {"maroc", "national", "morocco"}:
        return refuse("Les données couvrent des mailles du bassin du Tensift, pas tout le Maroc.")
    month = find_month(words)
    if said & {"scenario", "allocation"}:
        demo = json.loads((PROJECT_ROOT / "configs/demo_scenario.json").read_text("utf-8"))
        if match := re.search(r"offre\D{0,12}?(\d+(?:[ .]\d{3})*)", question.lower()):
            demo["supply_m3"] = float(re.sub(r"[ .]", "", match[1]))
        return {"tool": "run_scenario", "arguments": {"payload": demo}}
    if said & {"comment", "pourquoi", "why", "how", "guide", "methode", "limites", "what"} or (
            re.match(r"(?i)\s*(comment|pourquoi|why|how|what)\b", question)):
        return {"tool": "retrieve_documents", "arguments": {"query": question[:500]}}
    if said & {"prevision", "forecast", "prevoit"}:
        return {"tool": "get_forecast", "arguments": {"target_month": month}}
    if said & {"secheresse", "spi", "sec"}:
        arguments = {"month": month} if month else {}
        if zone := re.search(r"cell_\d\d\.\d\dN_\d\.\d{3}W", question):
            arguments["zone"] = zone[0]
        return {"tool": "get_zone_status", "arguments": arguments}
    return {"tool": "retrieve_documents", "arguments": {"query": question[:500]}}


def execute(state):
    return {"result": tools.call(state["tool"], state["arguments"])}


def number(value, digits=2):
    return f"{value:.{digits}f}".replace(".", ",")


def excerpt(text, question):
    """A short extract starting near the first matching word."""
    flat = " ".join(text.split())
    wanted = set(tokens(question))
    start = next((m.start() for m in re.finditer(r"\w+", flat)
                  if set(tokens(m[0])) & wanted), 0)
    start = max(0, start - 80)
    return ("…" if start else "") + flat[start:start + EXCERPT]


def write(tool, data, question=""):
    if tool == "get_zone_status":
        dry = "sec" if data["is_dry"] else "pas sous le seuil sec"
        return (f"Indice calculé : SPI-3 de {data['month'][:7]} pour {data['zone']} = "
                f"{number(data['spi3'])} ({dry}, seuil −1). Qualité : {data['quality_flag']}.")
    if tool == "get_forecast":
        return (f"Prévision rétrospective pour {data['target_month'][:7]} : SPI-3 = "
                f"{number(data['spi3_pred'])}, observé ensuite {number(data['observed_spi3'])}. "
                "Incertitude non estimable ; le modèle manque des mois secs.")
    if tool == "run_scenario":
        head = f"SCÉNARIO FICTIF (secteurs de démonstration), offre {data['supply_m3']:.0f} m³."
        if data["status"] != "feasible":
            return f"{head} Infaisable : {data['reason']}."
        return (f"{head} Manque total : {data['totals']['optimized']['total_deficit_m3']:.0f} m³. "
                + " ; ".join(f"{s['sector_id']} {s['allocation_m3']:.0f} m³"
                             for s in data["sectors"]) + ".")
    return "Passages trouvés :\n" + "\n".join(
        f"- {p['title']}, {p['section']} : « {excerpt(p['text'], question)} »"
        for p in data)


def consistent(tool, answer, data):
    """Every decimal written for a calculated value must come from the tool result."""
    if tool not in ("get_zone_status", "get_forecast"):
        return True
    allowed = {number(v) for v in data.values() if isinstance(v, float)}
    return set(re.findall(r"-?\d+,\d+", answer)) <= allowed


def synthesise(state):
    result = state["result"]
    if not result["ok"]:
        return {"outcome": "abstained", "sources": [],
                "answer": f"Je ne peux pas répondre : {result['reason']}."}
    answer = write(state["tool"], result["data"], state["question"])
    if not consistent(state["tool"], answer, result["data"]):
        return {"outcome": "abstained", "sources": [],
                "answer": "Réponse bloquée : incohérence entre le texte et les données."}
    return {"outcome": "answered", "answer": answer, "sources": result["sources"]}


def build():
    graph = StateGraph(State)
    graph.add_node("route", route)
    graph.add_node("execute", execute)
    graph.add_node("synthesise", synthesise)
    graph.add_edge(START, "route")
    graph.add_conditional_edges("route", lambda s: "execute" if s.get("tool") else END,
                                ["execute", END])
    graph.add_edge("execute", "synthesise")
    graph.add_edge("synthesise", END)
    return graph.compile()


GRAPH = build()


def ask(question):
    if not isinstance(question, str) or not 0 < len(question.strip()) <= 500:
        return {"outcome": "abstained", "tool": None, "sources": [], "mode": MODE,
                "answer": "Question de 1 à 500 caractères attendue."}
    state = GRAPH.invoke({"question": question})
    return {"outcome": state["outcome"], "tool": state.get("tool"), "answer": state["answer"],
            "sources": state["sources"], "mode": MODE}
