import json
from src.llm.gemini_client import call_gemini
from src.llm.prompts import build_decomposition_prompt

EXPECTED_KEYS = {"add", "sub", "mul", "div"}


def run(state: dict) -> dict:
    requirement = state["requirement"]
    prompt = build_decomposition_prompt(requirement)

    print("[DecompositionNode] Gemini を呼び出します...")
    raw = call_gemini(prompt)

    specs = json.loads(raw)

    if set(specs.keys()) != EXPECTED_KEYS:
        raise ValueError(f"LLM出力のキーが不正です: {list(specs.keys())}")

    print("[DecompositionNode] JSON パース成功")
    return {**state, "specs": specs, "llm_raw": raw}
