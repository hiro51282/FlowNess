DECOMPOSITION_PROMPT = """\
あなたは仕様分解エージェントです。
以下のrequirementを読み、四則演算（add / sub / mul / div）それぞれの仕様をJSON形式で出力してください。

# requirement
{requirement}

# 出力形式（厳守）
- JSONのみ出力する。説明文・コードブロック記号は含めない
- キーは必ず "add" / "sub" / "mul" / "div" の4つ
- 各値は仕様文字列（markdown形式）

例:
{{
  "add": "# add\\n\\n## 概要\\n加算を行う\\n\\n## 入力\\n- a: 数値\\n- b: 数値\\n\\n## 出力\\n- result: a + b",
  "sub": "...",
  "mul": "...",
  "div": "..."
}}
"""


def build_decomposition_prompt(requirement: str) -> str:
    return DECOMPOSITION_PROMPT.format(requirement=requirement)
