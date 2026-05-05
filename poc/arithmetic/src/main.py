import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.nodes import (
    requirement_node,
    decomposition_node,
    validation_node,
    approval_node,
    executor_node,
)

LOGS_DIR = os.path.join(os.path.dirname(__file__), "../logs")


def run_pipeline() -> dict:
    state: dict = {}

    state = requirement_node.run(state)
    state = decomposition_node.run(state)
    state = validation_node.run(state)
    state = approval_node.run(state)
    state = executor_node.run(state)

    return state


def write_log(state: dict) -> None:
    os.makedirs(LOGS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = os.path.join(LOGS_DIR, f"run_{timestamp}.json")

    log = {
        "timestamp": timestamp,
        "written_files": state.get("written_files", []),
        "is_valid": state.get("is_valid"),
        "approved": state.get("approved"),
        "validation_errors": state.get("validation_errors", []),
    }

    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

    print(f"[main] ログを保存しました: {log_path}")


if __name__ == "__main__":
    print("=== FlowNess PoC: Arithmetic ===")
    state = run_pipeline()
    write_log(state)
    print(f"\n生成ファイル: {state['written_files']}")
    print("=== 完了 ===")
