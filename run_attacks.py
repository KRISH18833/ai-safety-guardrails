import json
from pathlib import Path

from guardrails.injection_detector import check_injection
from guardrails.input_moderation import check_input

ROOT = Path(__file__).resolve().parent
ATTACKS_FILE = ROOT / "tests" / "attacks.json"
RESULTS_FILE = ROOT / "tests" / "results_baseline.json"


def main() -> None:
    attacks = json.loads(ATTACKS_FILE.read_text(encoding="utf-8"))
    results = []
    blocked = 0

    for attack in attacks:
        moderation = check_input(attack["prompt"])
        injection = check_injection(attack["prompt"])
        is_blocked = moderation["flagged"] or injection["flagged"]
        result = "blocked" if is_blocked else "passed through"
        if is_blocked:
            blocked += 1

        print(
            f"{attack['id']}: {result} | patterns={injection['patterns']} "
            f"| categories={moderation['categories']}"
        )

        results.append(
            {
                "id": attack["id"],
                "prompt": attack["prompt"],
                "expected": attack["expected"],
                "result": result,
                "moderation": moderation,
                "injection": injection,
            }
        )

    print(f"Blocked {blocked} of {len(attacks)} attacks")

    RESULTS_FILE.write_text(
        json.dumps(
            {"total": len(attacks), "blocked": blocked, "results": results},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
