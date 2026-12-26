"""Small independent fictional documentation corpus; no live LLM or employer data."""
import argparse
import json
import re
from pathlib import Path

DOCS = {
    "export": ("mesh export supported format", "GLB"),
    "render": ("render engine supported format", "PNG"),
    "undo": ("undo edit history action", "Ctrl+Z"),
    "save": ("save action backup project", "Ctrl+S"),
    "materials": ("material texture surface resolution", "2048 pixels"),
    "preview": ("preview viewport image resolution", "720 pixels"),
    "license": ("license commercial use export", "Allowed"),
    "account": ("account reset password email", "Email link"),
    "billing": ("business use billing invoice", "Monthly invoice"),
    "backup": ("recover account password backup", "Contact support"),
}
QUESTIONS = [
    ("01", "mesh export supported format", "export"),
    ("02", "revert edit history action", "undo"),
    ("03", "surface texture resolution", "materials"),
    ("04", "viewport preview image resolution", "preview"),
    ("05", "business use permission", "license"),
    ("06", "recover account password", "account"),
]
SYNONYMS = {"revert": "undo", "business": "commercial", "permission": "license", "recover": "reset"}


def tokens(text):
    return set(re.findall(r"\w+", text.lower()))


def run_case(case_id, query, target, improved):
    query_tokens = tokens(query)
    if improved:
        query_tokens |= {SYNONYMS[token] for token in query_tokens if token in SYNONYMS}
    ranked = sorted(DOCS, key=lambda doc_id: (-len(query_tokens & tokens(DOCS[doc_id][0])), doc_id))
    # A real, deliberately simple top-1 retriever and extractive response; not an LLM.
    chosen = ranked[0]
    return {"case_id": case_id, "question": query, "expected_answer": DOCS[target][1],
            "answer": DOCS[chosen][1], "relevant_ids": [target],
            "retrieved": [{"id": chosen, "text": "Question topic: " + DOCS[chosen][0]
                           + ". Answer: " + DOCS[chosen][1]}]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="rag-demo")
    args = parser.parse_args()
    folder = Path(args.out)
    folder.mkdir(parents=True, exist_ok=True)
    for name, improved in (("baseline", False), ("candidate", True)):
        cases = [run_case(*case, improved) for case in QUESTIONS]
        (folder / f"{name}.jsonl").write_text(
            "".join(json.dumps(case, ensure_ascii=False) + "\n" for case in cases), encoding="utf-8")
    print(f"Generated two runs of the fictional corpus in {folder}")


if __name__ == "__main__":
    main()
