REQUIRED_KEYS = {"add", "sub", "mul", "div"}


def run(state: dict) -> dict:
    specs = state["specs"]
    errors = []

    if set(specs.keys()) != REQUIRED_KEYS:
        errors.append(f"ファイル数またはキー名が不正: {list(specs.keys())}")

    for key in REQUIRED_KEYS:
        if key in specs and not specs[key].strip():
            errors.append(f"{key}.md の内容が空です")

    is_valid = len(errors) == 0

    if is_valid:
        print("[ValidationNode] OK")
    else:
        print(f"[ValidationNode] NG: {errors}")

    return {**state, "validation_errors": errors, "is_valid": is_valid}
