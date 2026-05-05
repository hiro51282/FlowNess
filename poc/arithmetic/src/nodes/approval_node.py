def run(state: dict) -> dict:
    if not state.get("is_valid"):
        raise RuntimeError(
            f"Approval拒否: Validationエラーあり: {state.get('validation_errors')}"
        )

    print("[ApprovalNode] 承認しました（暫定: Validation通過 = Approval通過）")
    return {**state, "approved": True}
