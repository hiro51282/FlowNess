# CHANGELOG

## [0.1.0] - 2026-04-28

### Initial Public Draft

FlowNess の思想を Public Repository として整理開始。

このバージョンは作れるもの、ではなく何を作ろうとしているのか

を明確にすることを目的とした最初の公開版です。

---

### Added

* README.md 初版作成
* Vision ドキュメント作成
* Comparison ドキュメント作成
* Future ドキュメント作成
* Problems ドキュメント作成
* Public Repository 構成の定義
* LICENSE 方針の整理
* NOTICE.md 作成
* CONTACT.md 作成
* CONTRIBUTING.md 作成

---

### Defined

* AIを個人の道具ではなく、組織の能力として扱う思想
* Node と dependency による AI 組織設計
* Validation First
* Diff First
* Human in the Loop
* Public / Private 分離
* 商用利用時の関与方針

---

### Confirmed by PoC

最小構成として

Spec → Code → Validation → Retry

の Hello World PoC を実施。

確認できたこと

* フェーズ分離は成立する
* validation を中心に retry loop を構築できる
* API 差し替え可能な構成にできる
* 成功よりも「失敗しても壊れない」が重要

---

### Notes

FlowNess はまだ完成した仕組みではありません。

現在は**思想 → 定義 → 構造**を固めている段階です。

Core Concepts と Architecture は継続設計中。

PoC は Python + LangGraph を利用していますが、
本番運用は別設計を前提としています。

## [0.2.0] - 2026-05-06

### Arithmetic PoC（Specification Decomposition）

四則演算APIの仕様を分解するPoCを追加。

requirement.md から

* add.md
* sub.md
* mul.md
* div.md

の4つの仕様ファイルを生成するパイプラインを実装。

---

### Added

* poc/arithmetic ディレクトリ追加
* Requirement → Decomposition → Validation → Approval → Executor のパイプライン実装
* Gemini を用いた仕様分解ノード（DecompositionNode）
* JSONベースの出力処理
* artifactsディレクトリへのファイル生成処理
* README（PoC解説）追加

---

### Confirmed by PoC

* LLMを単一ノードに限定する構造が成立する
* Stateベースのデータフローでノード分離が可能
* Validationを通さない限り適用されない構造が機能する
* エラー発生箇所（モデル名・パスなど）の特定が容易になる

---

### Notes

このPoCは「正しい仕様生成」ではなく

* 制御された生成が成立するか
* AIを工程として扱えるか

を検証するためのもの。

現時点では以下は未対応：

* Dependency管理
* Rollback
* 高度なValidation（スキーマ検証など）
* コード生成時の自然言語混入対策

次フェーズでは「生成 → 抽出 → 検証 → 適用」の分離強化を予定。
