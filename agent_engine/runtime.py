"""LLM access for the engine.

Replace `client` with the one from your Topics 1-3 runtime.py if you have it: anything with an
OpenAI-compatible `chat.completions.create` works.
"""
import os
from dataclasses import dataclass


@dataclass
class Completion:
    text: str
    input_tokens: int | None  # None = the provider did not report usage
    output_tokens: int | None


def model_name() -> str:
    return os.getenv("LLM_MODEL", "gpt-4o-mini")


def get_client():
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set; use the offline planner or configure a key")
    from openai import OpenAI
    return OpenAI(base_url=os.getenv("OPENAI_BASE_URL") or None, timeout=30, max_retries=2)


def chat(system: str, user: str, client=None) -> Completion:
    client = client or get_client()
    response = client.chat.completions.create(
        model=model_name(), temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
    )
    usage = response.usage
    return Completion(response.choices[0].message.content or "",
                      getattr(usage, "prompt_tokens", None), getattr(usage, "completion_tokens", None))
