from dotenv import load_dotenv
from typing import TypedDict
from langgraph.graph import StateGraph, END
from google import genai
import os

load_dotenv("poc/hello-world/.env")

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
def llm(prompt):
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt,
    )
    return response.text


def extract_spec(text):
    start = text.find("---SPEC---")
    end = text.find("---END---")

    if start == -1 or end == -1:
        raise ValueError("SPECフォーマット不正")

    return text[start:end + len("---END---")]


class State(TypedDict):
    spec: str
    code: str
    is_valid: bool


def node_a(state: State):
    print("A: spec生成")

    raw_spec = llm("""
あなたは仕様設計者です。
コードを書くな。
要求に含まれない要素を追加するな。
推測するな。

以下の形式“のみ”で出力しろ。
---SPEC--- から ---END--- の間以外に一切の文字を出力するな。

---SPEC---
入力:
出力:
制約:
言語:
---END---

要求:
PythonでHello, World!を出力
""")

    print(raw_spec)

    spec = extract_spec(raw_spec)

    return {
        "spec": spec
    }


def node_b(state: State):
    print("B: code生成")

    code = llm(f"""
あなたは実装者です。

以下の仕様に厳密に従え。
仕様以外の情報を使うな。

仕様に完全一致するコードを生成せよ。
出力内容は仕様の文字列と完全一致させること。
1文字でも違う場合は不正とする。

仕様は次のフォーマットで与えられる:
---SPEC---
入力:
出力:
制約:
言語:
---END---

仕様:
{state["spec"]}

出力ルール:
・コードのみ出力
・説明文は禁止
・コメント禁止
・余計な文章を一切書くな
""")

    print(code)

    return {
        "code": code
    }

def node_c(state: State):
    print("C: validation")

    is_valid = '"Hello, World!"' in state["code"]
    # is_valid = '"Hello, World!NG!"' in state["code"]

    return {
        "is_valid": is_valid
    }


def route(state: State):
    if state["is_valid"]:
        print("Validation OK → END")
        return END

    print("Validation NG → Bへ戻る")
    return "node_b"


graph = StateGraph(State)

graph.add_node("node_a", node_a)
graph.add_node("node_b", node_b)
graph.add_node("node_c", node_c)

graph.set_entry_point("node_a")

graph.add_edge("node_a", "node_b")
graph.add_edge("node_b", "node_c")

graph.add_conditional_edges(
    "node_c",
    route
)

app = graph.compile()

result = app.invoke({
    "spec": "",
    "code": "",
    "is_valid": False
})

print("\n=== RESULT ===")
print(result)
