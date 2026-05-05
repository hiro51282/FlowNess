import os

ARTIFACTS_DIR = os.path.join(os.path.dirname(__file__), "../../artifacts")


def run(state: dict) -> dict:
    if not state.get("approved"):
        raise RuntimeError("ExecutorNode: Approval が通っていません")

    specs = state["specs"]
    written = []

    os.makedirs(ARTIFACTS_DIR, exist_ok=True)

    for key, content in specs.items():
        path = os.path.join(ARTIFACTS_DIR, f"{key}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        written.append(f"{key}.md")
        print(f"[ExecutorNode] 書き込み完了: {key}.md")

    return {**state, "written_files": written}
