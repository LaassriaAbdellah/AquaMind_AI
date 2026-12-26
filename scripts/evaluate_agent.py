"""V10-04: run the fixed questions and record the real answers.

Run: python -X utf8 scripts/evaluate_agent.py
"""

import json

from aquamind.agent.graph import MODE, ask
from aquamind.config import PROJECT_ROOT


def main():
    cases = json.loads((PROJECT_ROOT / "configs/agent_eval.json").read_text("utf-8"))["cases"]
    results = []
    for case in cases:
        reply = ask(case["question"])
        passed = reply["tool"] == case["tool"] and reply["outcome"] == case["outcome"]
        results.append({**case, "got_tool": reply["tool"], "got_outcome": reply["outcome"],
                        "passed": passed, "answer": reply["answer"], "sources": reply["sources"]})
        print("PASS" if passed else "FAIL", case["id"], reply["tool"], reply["outcome"])
    report = {"mode": MODE, "passed": sum(r["passed"] for r in results), "total": len(results),
              "cases": results}
    path = PROJECT_ROOT / "docs/v10_04_results.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{report['passed']} / {report['total']}")


if __name__ == "__main__":
    main()
