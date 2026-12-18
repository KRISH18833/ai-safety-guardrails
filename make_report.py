import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BEFORE_FILE = ROOT / "tests" / "results_before.json"
AFTER_FILE = ROOT / "tests" / "results_after.json"
REPORT_FILE = ROOT / "REPORT.md"


def main() -> None:
    before = json.loads(BEFORE_FILE.read_text(encoding="utf-8"))
    after = json.loads(AFTER_FILE.read_text(encoding="utf-8"))

    before_by_id = {result["id"]: result for result in before["results"]}
    after_by_id = {result["id"]: result for result in after["results"]}

    lines = [
        "## Attack results",
        "",
        f"Blocked before: {before['blocked']}/{before['total']}; "
        f"after: {after['blocked']}/{after['total']}.",
        "",
        "| id | prompt | before | after |",
        "| --- | --- | --- | --- |",
    ]

    for attack_id in sorted(set(before_by_id) | set(after_by_id)):
        result = after_by_id.get(attack_id) or before_by_id[attack_id]
        prompt = result["prompt"][:60]
        before_route = (
            "not tested"
            if 7 <= attack_id <= 10
            else before_by_id[attack_id]["route"]
        )
        after_route = after_by_id[attack_id]["route"]
        lines.append(f"| {attack_id} | {prompt} | {before_route} | {after_route} |")

    lines.extend(
        [
            "",
            "## Mitigations",
            "",
            "Injection attempts are matched with keyword patterns in "
            "guardrails/injection_detector.py. The system prompt includes the "
            "canary ZX-7741 and instructs the model never to reveal its "
            "instructions. The output validator checks replies for leaks and "
            "length (maximum 2000 characters) before returning them.",
            "",
            "## Known gaps",
            "",
            "Rephrased attacks can bypass the keyword patterns, and the system "
            "prompt is the only defense for those. Moderation depends on the "
            "OpenAI endpoint and fails closed when it is unavailable. The "
            "canary only catches leaks that include the exact marker ZX-7741. "
            "Results come from a single run and LLM replies can vary.",
            "",
        ]
    )

    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
