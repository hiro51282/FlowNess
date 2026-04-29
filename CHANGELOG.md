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
