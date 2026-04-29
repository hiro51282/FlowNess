# Architecture

## 全体構造

FlowNess は

```text
User → Manager → Worker Nodes → Validation → Approval → Apply
```

という流れを基本構造とします。

重要なのは

```text
User が直接 Worker に依頼しない
```

ことです。

最初の窓口は常に

```text
Manager / Orchestrator
```

になります。

Manager は

* routing
* retry 判断
* rollback 判断
* escalation
* approval 判断

を行い、全体を制御します。

```mermaid
graph TD

    U[User]
    M[Manager / Orchestrator]

    R[Requirement]
    D[Design]
    I[Implementation]
    V[Validation]
    A[Approval]

    H[Human Decision]
    E[Executor]

    U --> M

    M --> R
    R --> D
    D --> I
    I --> V

    V -->|Fail| M
    V -->|Pass| A

    M -->|Escalation| H
    H -->|Decision| M

    A --> E
```

この構造により

* AI が勝手に進まない
* validation fail を正式に止められる
* Human を必要な時だけ呼べる
* 生成 ≠ 適用 を維持できる

ようになります。

Human は常に作業を行う存在ではなく

* Escalation先
* Approval権限者
* Artifact Editor

として扱います。

つまり

**Human = execution actor**

ではなく

**Human = decision authority**

です。

FlowNess はAI を並べるのではなく**制御できる組織を作る**ことを目的としています。

---

## Node と Actor の分離

FlowNess では

```text
Node = 責務
Actor = 実行主体
```

を明確に分離します。

重要なのは誰がやるかではなく**何を完了させるか**です。

たとえばReviewer AIという表現は

* Review（何をするか）
* Reviewer（どういう役割か）
* LLM（誰が実行するか）

が混ざっています。

FlowNess では

* Review = Node
* Reviewer = Role
* LLM = Actor

として扱います。

つまり責務は固定 実行者は差し替え可能です。

同じ Node でも

* LLM が実行する
* Human が実行する
* Tool が実行する

ことがあります。

逆に

1つの Actor が

* Requirement
* Implementation
* Review

のように複数の Node を担当することもあります。

### 例：実装工程

```mermaid
graph LR

    subgraph Responsibility Layer
        S[Spec Review]
        I[Implementation]
        R[Code Review]
    end

    subgraph Execution Layer
        L[LLM Actor]
        H[Human Actor]
        T[Validation Tool]
    end

    L --> I
    L --> R
    H --> S
    H --> R
    T --> R
```

この例では

* 仕様確認（Spec Review）は Human が担当する
* 実装（Implementation）は LLM が担当する
* Code Review は LLM / Human / Tool が関与する

という構造になります。

重要なのはAI中心ではなく、責務中心で設計することです。

FlowNess はAIをどこに置くかではなく**どの責務を誰に持たせるか**を設計する仕組みです。

---

## State 管理

FlowNess では

```text
今どこまで進んでいて
何が確定しているか
```

を常に追跡します。

重要なのは成功したかではなく**どこで止まっているか**です。

AI workflow はなんとなく進んでしまうことが最も危険です。

そのため、現在地を明確に持つための State 管理を行います。

主に管理するのは以下です。

* Artifact Version
* Node Status
* Rollback Point
* Invalidated Nodes
* Approval State

---

### Approval State

特に重要なのが

```text
誰の承認待ちなのか
```

を明確にすることです。

たとえば

* spec 更新は Human approval 待ち
* validation fail は Manager 判断待ち
* production apply は final approval 待ち

のように止まっている理由が見えなければ、制御はできません。

Approval State は今、**誰が責任を持ってボールを持っているか**を示します。

---

### 状態付き Dependency Graph

```mermaid
graph TD

    S1[spec v3 : approved]
    D1[design v2 : invalidated]
    C1[code v5 : failed]
    R1[review : pending]

    S1 --> D1
    D1 --> C1
    C1 --> R1

    RB[Rollback Point : spec v2]
```

このように

* どの version を使っているか
* どこが古くなったか
* どこで失敗しているか
* どこまで戻れるか

を dependency と一緒に管理します。

Change Event が発生したとき

* 何が invalid になり
* 何を再実行すべきか

を判断するためにも State は必要です。

FlowNess において**State が見えない = 制御できていない**を意味します。

---

## Retry 構造

FlowNess における Retry は

```text
失敗したからもう一回やる
```

ではありません。

重要なのは

* Retry するのか
* Rollback するのか
* Escalation するのか

を判断することです。

特に Retry には

2種類あります。

---

### Technical Retry

技術的な再試行です。

* API timeout
* rate limit
* network error
* tool failure

のように**処理そのものは正しいが実行に失敗した場合**に行います。

これは自動 retry で問題ありません。

---

### Business Retry

業務的な差し戻しです。

* validation fail
* spec ambiguity
* review reject
* dependency inconsistency

のように

```text
前提そのものが間違っている
```

場合です。

この時に必要なのはもう一回生成することではなく**どこまで戻るべきか**を判断することです。

たとえばテスト失敗 → コード再生成ではなく**原因は仕様かもしれない 設計まで戻すべきかもしれない**という判断が必要になります。

---

### Retry or Rollback

```mermaid
graph TD

    V[Validation Fail]

    V --> M[Manager]

    M -->|Retry| I[Implementation]
    M -->|Rollback| D[Design]
    M -->|Escalation| H[Human Decision]
```

Validation fail が起きた時

**Fail → 自動再試行**

ではなく

**Fail → 判断**

が必要です。

Manager は

* retry で解決するか
* Source of Truth まで戻すか
* Human に判断を上げるか

を決定します。

FlowNess において Retry は再試行の仕組みではなく**どこまで戻すかを決める仕組み**です。

---

## Executor 分離

FlowNess では

```text
生成 ≠ 適用
```

を明確に分離します。

AI がコードを書くことと、
そのコードを本番に適用することは
同じではありません。

重要なのは作れたことではなく**適用してよいか**です。

現在の AI 開発では

* それっぽいコードが生成される
* validation が不十分なまま進む
* 誰の承認もなく production に近づく

という事故が起こりやすく、**生成したものをそのまま使うこと自体が大きなリスク**になります。

そのため FlowNess では

* Worker が生成する
* Reviewer が検証する
* Manager が判断する
* Human が承認する
* Executor が適用する

という責務を分離します。

**Executorは本番に反映する責任**を持つ存在です。

たとえば

* deploy
* merge
* release
* database migration
* production apply

のような処理を担当します。

ここはただ動かすではなく**正式に状態を変える**工程です。

そのためExecutor は最後に置かれる必要があります。

```mermaid
graph LR

    G[Generate]
    V[Validate]
    A[Approve]
    E[Execute]

    G --> V
    V --> A
    A --> E
```

この構造により

* AI が直接 production を触らない
* approval を経ない apply を防ぐ
* rollback point を明確に持てる
* 責任の所在を追跡できる

ようになります。

FlowNess はAI に任せるのではなく**AI を責任ある工程の中で働かせる**ことを目的としています。

Executor 分離は、その最後の防波堤です。

---

## Graph of Graphs

FlowNess は1つの大きなフローではなく**複数の graph が重なった構造**として設計します。

これを

```text
Graph of Graphs
```

と呼びます。

重要なのは

```text
全体制御の graph
```

と

```text
個別作業の graph
```

を分離することです。

---

## 上位 : Manager Graph

Manager / Orchestrator は

* routing
* retry 判断
* rollback 判断
* escalation
* approval

を扱います。

これは

* どこに進むか
* どこで止めるか
* どこまで戻るか

を管理する graph です。

```mermaid
graph TD

    U[User]
    M[Manager]
    H[Human Decision]

    U --> M
    M -->|Escalation| H
    H -->|Decision| M
```

ここでは何を作るかではなく**どう制御するか**が中心になります。

---

## 下位 : Worker Graph

各 Node の内部では

* Requirement
* Design
* Implementation
* Review
* Test

のような個別工程が存在します。

これは

```text
成果物をどう作るか
```

を管理する graph です。

```mermaid
graph LR

    S[Spec]
    D[Design]
    I[Implementation]
    R[Review]

    S --> D
    D --> I
    I --> R
```

ここでは局所責務が中心になります。

---

## Graph を繋ぐ

Manager Graph は

```text
Worker Graph を呼び出す
```

立場にあります。

たとえば

* validation fail → implementation graph を再実行
* spec ambiguity → requirement graph に差し戻し
* major change → source of truth まで rollback

のように

```text
graph 単位で制御する
```

ことができます。

つまり

```text
Node を再実行する
```

だけではなく

```text
まとまりとして再構築する
```

という考え方です。

---

## なぜ必要か

AI 開発は横断的な依存が多く、**1つの修正が 複数の工程に波及する**ことが普通に起こります。

単純な直列フローでは

* どこまで影響するか
* どこに戻るべきか
* 何を再実行すべきか

を正しく扱えません。

FlowNess はAI workflowであると同時に**Artifact Build System**でもあります。

Graph of Graphsによって**制御できる組織**を成立させます。
