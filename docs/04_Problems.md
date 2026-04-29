# Problems

## 成果物の 1:N 問題

1つの要求から

```text
複数の成果物
```

が生まれることは普通に起こります。

たとえば

```text
四則演算 API
```

という要求から

* add.md
* sub.md
* mul.md
* div.md

のような仕様書が生成されるとします。

ここまでは単なる分割です。

問題はそれらが独立ではないことです。

たとえば

**mul は add を参照して実装される**

のであれば

**mul だけを見て実装する**

ことは危険になります。

重要なのは

```text
mul depends on add
```

という dependency があることだけではありません。

本質は

```text
mul Node は
mul.md + add.md
という Artifact Set を前提に成立する
```

ことです。

つまり

* add は独立して再実行できる
* mul は add + mul.md を前提に再評価される

という差が発生します。

これは

**複数ファイルを管理する**

問題ではなく

**依存を持ったまとまりを管理する**

問題です。

AI が各成果物を個別に扱うと

* 前提の抜け漏れ
* dependency の見落とし
* 横断的な仕様破綻
* 再実行時の整合性崩壊

が起こりやすくなります。

特に変更が発生した時どこまで波及するかを判断できないことが大きな問題です。

そのため**Artifact を単体ではなく Dependency Graph として管理する**必要があります。

FlowNess が扱いたいのはファイルではなく**責務を成立させる依存のまとまり**です。

```mermaid
graph TD

    API[四則演算 API]

    AJ[add.impl]
    MJ[mul.impl]
    SJ[sub.impl]
    DJ[div.impl]

    subgraph Artifact Set
        AM[/add.md/]
        MM[/mul.md/]
    end

    API --> AM
    API --> SM
    API --> DM
    API --> MM

    SM[/sub.md/]
    DM[/div.md/]

    AM --> AJ
    MM --> MJ
    SM --> SJ
    DM --> DJ

    AM --> MM
    AJ --> MJ
```

この例では

* add.md は add.impl を独立して成立させる
* mul.impl は mul.md だけではなく add.md と add.impl を前提に成立する

ため、

```text
mul を再評価する時は
mul.md だけでは足りない
```

ことがわかります。

重要なのは

```text
mul という Node を成立させるために
どの Artifact Set が必要か
```

であり、単なるファイル参照ではありません。

---

## N参照問題

AI に

```text
全部を渡す
```

ことは、一見すると便利です。

* 全ての仕様
* 全てのコード
* 全ての履歴
* 全ての会話
* 全ての判断材料

を見せれば、より賢く判断してくれそうに見えます。

しかし実際には全部見えている神AIを作るほど、制御は壊れやすくなります。

重要なのは**見える ≠ 見るべき**ということです。

たとえば

mul の実装者には

* add.md
* mul.md

は必要です。

しかし

* div.md
* unrelated feature
* production secret

は不要です。

不要な情報を見せると

* 勝手に補完する
* 存在しない dependency を作る
* 関係ない前提を拾う
* 説明できない判断をする

といった問題が起こります。

これは単なる情報量の問題ではなく責務境界の問題です。

FlowNess では**必要最小限の Artifact Setだけを渡すこと**を重視します。

つまり何を見せるかよりも**何を見せないか**を先に設計します。

これは Actor の**観測可能範囲**を定義することでもあります。

Node が責務を持つなら**その責務に必要な情報だけを見る**べきです。

FlowNess が避けたいのは**全部知っているから、なんとなく正しそうに進む**ことです。

必要なのは**局所責任を持った判断**であり、N参照問題はそのための境界設計です。

```mermaid
graph TD

    subgraph Bad Example : 全部見せる
        A1[/add.md/]
        S1[/sub.md/]
        D1[/div.md/]
        M1[/mul.md/]
        X1[unrelated feature]

        W1[mul implementer]

        A1 --> W1
        S1 --> W1
        D1 --> W1
        M1 --> W1
        X1 --> W1
    end

    subgraph Good Example : 局所最適
        A2[/add.md/]
        M2[/mul.md/]

        W2[mul implementer]

        A2 --> W2
        M2 --> W2
    end
```

右側では

```text
関係ない Artifact まで全部見えている
```

ため

* 勝手な補完
* 不要な dependency の生成
* 説明できない判断

が起こりやすくなります。

左側では

```text
mul の責務に必要な Artifact Set だけを渡す
```

ことで、局所責任の中で判断できます。

FlowNess が目指すのは賢い万能AIではなく**必要なものだけを見て、責務を果たす Worker**です。

---

## Rollback 問題

失敗した時に重要なのは

```text
もう一回やる
```

ことではなく

```text
どこまで戻るべきか
```

を判断することです。

AI 開発では

* validation fail
* review reject
* dependency inconsistency
* spec ambiguity

のような失敗が頻繁に発生します。

この時に**とりあえず再生成する**を繰り返すと、 問題の原因を見失います。

たとえばテスト失敗 → code を再生成としても実際の原因が

* 設計ミス
* spec の曖昧さ
* requirement の不足

であれば、
Implementation を何度やり直しても解決しません。

重要なのは失敗した場所ではなく**責任を戻すべき場所**です。

つまり

* code が壊れたのか
* design が間違っていたのか
* spec 自体が不足していたのか

を判断し、**Source of Truth まで戻す**必要があります。

Rollback は失敗した Node に戻るではなく**正しい責任地点に戻る**ことです。

```mermaid
graph TD

    R[Requirement]
    D[Design]
    I[Implementation]
    V[Validation Fail]
    M[Manager]

    R --> D
    D --> I
    I --> V
    V --> M

    M -->|Retry| I
    M -->|Rollback| D
    M -->|Rollback Further| R
```

このように

**Fail → Retry**

ではなく

**Fail → 判断 → Retry or Rollback**

が必要です。

Rollback が曖昧だと

* 同じ失敗を繰り返す
* 場当たりの修正が増える
* 再実行時に破綻する
* 誰も責任を持たない

という問題が起こります。

FlowNess が管理したいのはどこで失敗したかではなく**どこまで戻れば未来でも壊れないか**です。

---

## Access Control 問題

AI に

```text
必要な情報を渡す、ことと、渡してよい情報を制御する
```

ことは別の問題です。

N参照問題が責務境界の話なら、

Access Control は**権限境界**の話です。

たとえばmul の実装者に

* add.md
* mul.md

を渡すのは自然です。

しかし

* production secret
* deploy credential
* database password
* rollback privilege
* approval authority

まで渡す必要はありません。

便利だから全部渡すをすると、

* 不要な production 操作
* 誤った deploy
* 権限逸脱
* 説明できない変更

が発生します。

特に危険なのは**見えているから使ってしまう**ことです。

AI は**与えられたものを前提に最適化する**ため、不要な権限を持たせるほど 事故の範囲が広がります。

重要なのは**できる≠やってよい**ということです。

FlowNess では

* 見る権限
* 変更する権限
* 承認する権限
* 本番適用する権限

を明確に分離します。

たとえば

* Worker は code を生成できる
* Reviewer は validation を返せる
* Manager は rollback を判断できる
* Human は final approval を持つ
* Executor だけが production を変更できる

という構造です。

```mermaid
graph TD

    W[Worker]
    R[Reviewer]
    M[Manager]
    H[Human Approval]
    E[Executor]
    P[Production]

    W --> R
    R --> M
    M --> H
    H --> E
    E --> P
```

このように**生成 ≠ 適用**を守ることで全部変えられる神AIを作らないようにします。

FlowNess が管理したいのは誰が見えるかだけではなく**誰が正式に変えられるか**です。

---

## Dependency 自動生成問題

Dependency を

```text
全部手で定義する
```

のは現実的ではありません。

しかし

```text
全部を AI に自動生成させる
```

のも危険です。

ここが Dependency 管理の最も難しい部分です。

たとえば**mul は add に依存する**のような明示的な dependency は比較的わかりやすいです。

しかし実際の開発では

* 共通 utility
* hidden side effect
* implicit business rule
* DB migration dependency
* reviewer only knowledge

のような**明文化されていない dependency**が大量に存在します。

AI は**見えている dependency**は拾えます。

しかし**組織が暗黙で持っている dependency**は漏れやすく、 逆に**存在しない dependencyを勝手に作る**こともあります。

たとえば

* 念のため全部依存にする
* 関係ない成果物まで再実行する
* 不要な rollback が発生する

といった問題です。

重要なのはdependency を自動生成することではなく**dependency を誰が確定するか**です。

FlowNess では

**AI は dependency を提案する Human / Manager が正式に確定する**

という構造を取ります。

たとえば

```text
mul は add に依存している可能性があります
再評価対象に含めますか？
```

のように推定までは AI が行い、

```text
正式な Change Event
```

として扱うかは approval を通します。

```mermaid
graph TD

    A[AI Suggestion]
    M[Manager Review]
    H[Human Approval]
    G[Dependency Graph Update]

    A --> M
    M --> H
    H --> G
```

このように自動生成ではなく**提案 + 承認**として扱うことで

* dependency の漏れ
* 過剰な依存
* 説明できない再実行

を防ぎます。

FlowNess が管理したいのは**Graph を作ること**ではなく**責任を持てる Dependency を残すこと**です。

---

## 本番実装問題

FlowNess の思想は

```text
PoC では動く
```

だけでは意味がありません。

重要なのは

```text
本番で責任を持って運用できるか
```

です。

AI workflow は試作段階では

* Python
* 単一スクリプト
* 手動運用
* 人の記憶による判断

でも成立します。

しかし本番運用では

* 監査できること
* 再現できること
* rollback できること
* 権限を制御できること
* 誰が何を決めたか追えること

が必要になります。

つまり**動く ≠ 運用できる**です。

たとえばAI が勝手に再実行したよりも

* 誰の判断で
* どこまで戻して
* なぜ再実行したのか

を説明できることの方が重要です。

PoC では便利が勝ちます。

本番では説明責任が勝ちます。

そのため FlowNess は**最初から本番を前提に設計する**必要があります。

たとえば

* state を永続化する
* approval log を残す
* dependency graph を再現可能にする
* rollback point を明示する
* executor を分離する

といった構造です。

また

* PoC は Python
* 本番は Java

のように試作と運用で実装が変わることも普通に起こります。

ここで重要なのは言語ではなく**責務と制御構造が保たれているか**です。

FlowNess はPython 製の便利ツールではなく**監査可能な組織構造**

を目指します。

本番実装問題とは

```text
この思想を
ちゃんと現実の運用に落とせるか
```

という最後の壁です。
