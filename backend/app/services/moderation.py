import os
import time

from openai import OpenAI

MODERATION_TIMEOUT = int(os.getenv("MODERATION_TIMEOUT", "10"))


class ModerationUnavailableError(Exception):
    pass


def check_moderation(text: str) -> bool:
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        timeout=MODERATION_TIMEOUT,
    )
    start = time.perf_counter()
    print(f"[MODERATION] Checking...")

    try:
        response = client.moderations.create(input=text)
    except Exception:
        elapsed = time.perf_counter() - start
        print(f"[MODERATION] Error in {elapsed:.2f}s")
        raise ModerationUnavailableError("Moderation API unavailable")

    flagged = response.results[0].flagged
    elapsed = time.perf_counter() - start
    status = "Blocked" if flagged else "Passed"
    print(f"[MODERATION] {status} in {elapsed:.2f}s")

    return not flagged
