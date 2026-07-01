import os
import time

from openai import AsyncOpenAI

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_TIMEOUT = int(os.getenv("OPENAI_TIMEOUT", "30"))


async def generate_haiku(prompt: str) -> str:
    start = time.perf_counter()
    print(f"[HAIKU] Generating haiku...")

    try:
        client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=OPENAI_TIMEOUT,
        )
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as exc:
        elapsed = time.perf_counter() - start
        print(f"[HAIKU] Error in {elapsed:.2f}s: {exc}")
        raise

    content = response.choices[0].message.content or ""
    elapsed = time.perf_counter() - start
    print(f"[HAIKU] Haiku generated in {elapsed:.2f}s")

    return content
