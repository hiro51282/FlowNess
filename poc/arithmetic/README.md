# Arithmetic PoC（四則演算仕様分解）

## 概要

このPoCでは、四則演算APIの要求（requirement.md）から、

* add.md
* sub.md
* mul.md
* div.md

の4つの仕様ファイルを生成することを目的としています。

FlowNessの考え方に基づき、AIの生成をそのまま適用せず、
「工程」として制御する構造を検証しています。

---

## FlowNessの考え方
![](./../../images/arithmetic.webp)

AIを「一発で全部やるもの」として扱うのではなく、工程として分解して扱います。

* Requirement → Decomposition → Validation → Approval → Executor に分ける
* 「生成」と「適用」は分離する
* LLMは提案のみを行い、適用は別レイヤで制御する

---

## 今回のPoCのスコープ

今回の実験では、以下の範囲に限定しています。

* requirement.md を入力として受け取る
* LLM（Gemini）で仕様を分解する
* JSONとして構造化されたデータを受け取る
* Validationを通す
* Approvalを通す（暫定ルール）
* ファイルとして書き込む

今回のPoCでは、Dependency（成果物間の依存関係管理）は扱っていません。

フローは以下の通りです。

```mermaid
flowchart TD
```

また、今回のPoCの範囲は次の通りです。

```mermaid
flowchart TD
  subgraph PoC
    A[requirement.md] --> B[Decomposition :Gemini]
    B --> C[Validation]
    C --> D[Approval]
    D --> E[artifacts/*.md]
  end

  %% 未来（薄い要素のイメージ）
  E -.-> F[Implementation（未実装）]
```

---

## 各ノードの役割

### DecompositionNode

* LLMを呼び出す唯一のノード
* requirementを元に仕様を分解
* JSON形式で結果を返す

### ValidationNode

* 必要なキーの存在チェック
* contentの存在チェック

今回のPoCでは、Validationはフォーマットの成立確認に限定しており、
スキーマ検証や内容の妥当性チェックまでは行っていません。

### ApprovalNode

* Validationが通った場合のみOK
* 現状は単純なルール

今回のPoCでは、Manager（人間による判断）は簡略化されており、
Validation結果をそのまま承認条件として扱っています。

### ExecutorNode

* stateから内容を取得
* ファイルとして書き込む
* LLMの出力内容には関与しない

---

## 実装のポイント

### Stateベースのデータフロー

ノード間はstateのみで情報を受け渡します。

* 各ノードはstateを受け取り
* 処理を行い
* stateを返す

という構造になっています。

### LLM出力の扱い

```python
raw = call_gemini(prompt)
specs = json.loads(raw)
```

LLMの出力は文字列として扱わず、
JSONとしてパースして構造化データとして扱います。

---

## ソースレビュー（PoC所感）

### 良い点

* ノード分離が明確（Decomposition / Validation / Approval / Executor）
* LLMは1箇所のみで使用されている（責務分離ができている）
* Executorはstateのみを参照してファイルを書き込む（副作用が局所化）
* LLM出力をJSONとしてパースしてから扱っている（最低限の安全性）

### 気になった点（PoCゆえの割り切り）

* EXPECTED_KEYS のハードコード（四則演算専用）
* Stateがdictベースで型がない（拡張時に壊れやすい）
* Nodeのインターフェースが暗黙（runメソッドの契約がコード上に表現されていない）
* Validation失敗時の戦略が弱い（Retry / Rollback未定義）

### 全体評価

* 構造は良い（FlowNessの核は成立）
* 実装は素直（仕様通り）
* 設計はPoCレベル（抽象化・再利用性はこれから）

---

## 今後の課題：コード生成への拡張

### 自然言語混入問題

LLMにコードを生成させる場合、説明文やコメントなどの自然言語が混入するリスクがあります。

### 現状の課題

* Executorはcontentをそのまま書き込むだけ
* コードと説明の区別がない
* 実運用では不正なファイルが生成される可能性がある

### 必要な対応

* コードブロックの抽出（```で囲まれた部分のみ取得）
* 形式チェック（言語ごとの最低限の構文確認）
* 差分生成（既存ファイルとの差分を明示）

### 方向性

* Executor前に「コード抽出層」を追加する
* LLM出力をそのまま信用しない
* 「生成」と「適用」の間にもう一段の制御を入れる

### ポイント

FlowNessの思想を維持するためには

* LLM出力 = 未検証データ
* 実際のコード = 検証済みデータ

として扱う必要があります

---

## まとめ

このPoCは「正しい仕様を生成すること」ではなく、

* AIを工程として扱えるか
* 制御された生成が成立するか

を検証するためのものです。

まずは小さく成立させることを目的とし、
そこから拡張していく前提で設計されています。

---
