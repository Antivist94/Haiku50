import os
import time

from openai import AsyncOpenAI

MODERATION_TIMEOUT = int(os.getenv("MODERATION_TIMEOUT", "10"))


class ModerationUnavailableError(Exception):
    pass


async def check_moderation(text: str) -> bool:
    start = time.perf_counter()
    print(f"[MODERATION] Checking...")

    try:
        client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=MODERATION_TIMEOUT,
        )
        response = await client.moderations.create(input=text)
    except Exception:
        elapsed = time.perf_counter() - start
        print(f"[MODERATION] Error in {elapsed:.2f}s")
        raise ModerationUnavailableError("Moderation API unavailable")

    flagged = response.results[0].flagged
    elapsed = time.perf_counter() - start
    status = "Blocked" if flagged else "Passed"
    print(f"[MODERATION] {status} in {elapsed:.2f}s")

    return not flagged
