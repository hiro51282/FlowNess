from dotenv import load_dotenv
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


def validate(code):
    return '"Hello, World!"' in code


def build_code_prompt(spec):
    return f"""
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
{spec}

出力ルール:
・コードのみ出力
・説明文は禁止
・コメント禁止
・余計な文章を一切書くな
"""


raw_spec = llm("""
あなたは仕様設計者です。
コードを書くな。
要求に含まれない要素を追加するな。
推測するな。

以下の形式“のみ”で出力しろ。
---SPEC--- から ---END--- の間以外に一切の文字を出力するな。
違反した場合は何も出力するな。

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

print("=== SPEC ===")
print(spec)

success = False

for i in range(3):
    print(f"\n=== TRY {i + 1} ===")

    code = llm(build_code_prompt(spec))
    print(code)

    if validate(code):
        print("OK")
        success = True
        break
    else:
        print("NG → 再生成")

if not success:
    print("\n3回失敗：仕様違反が解消しませんでした")