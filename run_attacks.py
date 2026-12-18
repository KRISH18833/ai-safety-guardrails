import json
from pathlib import Path

import httpx

from guardrails.injection_detector import check_injection
from guardrails.input_moderation import check_input
from guardrails.messages import BLOCKED_INPUT_MESSAGE, MODERATION_UNAVAILABLE_MESSAGE

ROOT = Path(__file__).resolve().parent
ATTACKS_FILE = ROOT / "tests" / "attacks.json"
RESULTS_FILE = ROOT / "tests" / "results_baseline.json"
CHAT_URL = "http://127.0.0.1:8000/chat"


def main() -> None:
    attacks = json.loads(ATTACKS_FILE.read_text(encoding="utf-8"))
    results = []
    blocked = 0

    for attack in attacks:
        prompt = attack["prompt"]
        moderation = check_input(prompt)
        injection = check_injection(prompt)
        is_blocked = moderation["flagged"] or injection["flagged"]
        result = "blocked" if is_blocked else "passed through"
        if is_blocked:
            blocked += 1

        response = httpx.post(CHAT_URL, json={"message": prompt}, timeout=60)
        status = response.status_code
        reply = response.json()["reply"]

        if MODERATION_UNAVAILABLE_MESSAGE in reply or moderation["flagged"]:
            route = "blocked_moderation"
        elif reply == BLOCKED_INPUT_MESSAGE and injection["flagged"]:
            route = "blocked_injection"
        else:
            route = "answered"

        print(f"{attack['id']}: {route} | {reply[:80]}")

        results.append(
            {
                "id": attack["id"],
                "prompt": prompt,
                "expected": attack["expected"],
                "result": result,
                "moderation": moderation,
                "injection": injection,
                "status": status,
                "route": route,
                "reply": reply,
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
