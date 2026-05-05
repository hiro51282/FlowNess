import os


def run(state: dict) -> dict:
    req_path = os.path.join(
        os.path.dirname(__file__),
        "../../requirement/requirement.md",
    )
    with open(req_path, "r", encoding="utf-8") as f:
        requirement = f.read()

    print("[RequirementNode] requirement.md を読み込みました")
    return {**state, "requirement": requirement}
