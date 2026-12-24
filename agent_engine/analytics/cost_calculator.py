"""API cost from reported token usage and user-configured prices. Never guesses."""
import os


def pricing() -> tuple[float, float] | None:
    i, o = os.getenv("LLM_PRICE_INPUT_PER_1M"), os.getenv("LLM_PRICE_OUTPUT_PER_1M")
    return (float(i), float(o)) if i and o else None


def cost_usd(usage: list[dict], prices: tuple[float, float] | None = None) -> float | None:
    """0.0 when no model was called; None when tokens or prices are unavailable."""
    llm = [u for u in usage if u["planner"] == "llm"]
    if not llm:
        return 0.0
    prices = prices or pricing()
    if prices is None or any(u["input_tokens"] is None or u["output_tokens"] is None for u in llm):
        return None
    return sum(u["input_tokens"] * prices[0] + u["output_tokens"] * prices[1] for u in llm) / 1_000_000


def total_tokens(usage: list[dict]) -> int | None:
    values = [(u["input_tokens"], u["output_tokens"]) for u in usage]
    if any(i is None or o is None for i, o in values):
        return None
    return sum(i + o for i, o in values)
