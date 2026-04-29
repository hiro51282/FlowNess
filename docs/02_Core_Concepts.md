# Core Concepts

## Node

Node は責務単位です。

AI そのものでも、人間そのものでもありません。

```text
この箱の中で何をするのか
何を達成するのか
```

を定義する最小単位です。

たとえば

* 要件を整理する
* 仕様を書く
* 設計を行う
* 実装する
* 検証する
* 承認する
* 差し戻しを判断する

のようなものが Node になります。

重要なのは誰がやるかではなく**何を完了させる**か

です。

人を割り当てるなら手で書くことになるし、
AI を割り当てるなら AI が書くことになる。

どちらであっても共通して求められるのは**責務を果たすこと**です。

そのため

* Worker
* Reviewer
* Designer
* Tester

のようなものは**人の種類**ではなく責務の種類として捉えます。

FlowNess では

* Review = Node
* Reviewer = Actor

のように分離して扱います。

Node は単なる処理の箱ではなく**責任を持つ工程**です。

各 Node は

* input
* output
* dependency
* validation rule
* retry policy
* escalation condition

を持ちます。

つまり

* 何を根拠に
* 何を作り
* どこで止まり
* 誰に戻すか

まで含めて定義されます。

FlowNess が単なるフロー図ではなく**制御可能な組織**を目指すのは、 Node に責任を持たせるためです。

---

## Actor

Actor は

```text
Node を実行する主体
```

です。

責務そのものではなく、
責務を実際に担う実行者を指します。

たとえば

* LLM
* Human
* External Tool
* Executor
* CI
* Validation Engine

などが Actor になります。

重要なのは何をするかではなく**誰がそれを実行できるか**です。

FlowNess では

* Review = Node
* Reviewer = Actor Role

のように分離して扱います。

つまりReviewerは Actor の種類ではなく**その時に担う役割**です。

同じ LLM でも

* Spec Writer
* Reviewer
* Manager

として振る舞うことができます。

Actor に重要なのは**権限**と**見てよい範囲**です。

特に**どの Artifact を参照できるか**を明確に定義します。

たとえば

* 実装者は Spec1 と Spec2 だけを見る
* Reviewer は spec と code の両方を見る
* production 変更は approval 必須

のように**全部見えている神AI**を作らないことを重視します。

不要な情報を見せないことが
ハルシネーション抑制の重要な手段だからです。

そのため Actor は

```text
実行者 + 権限境界 + 観測可能範囲
```

として定義されます。

---

## Manager / Orchestrator

Manager / Orchestrator は

```text
全体統制を行う Node
```

です。

個別の作業を担当する Node ではなく、

* どこで止めるか
* どこに戻すか
* 誰に判断を上げるか

を決める責任を持ちます。

人間の組織で言えば

* PM
* Manager
* 責任者

に近い役割です。

ただし

Manager = 人では

ありません。

FlowNess ではManager = orchestration responsibilityとして扱います。

Actor は

* LLM
* Human

どちらでも構いません。

重要なのは**全体を見て正式な判断を行うこと**です。

Manager / Orchestrator は

* retry 判断
* rollback 判断
* escalation
* human call
* routing
* priority control

を担当します。

たとえば

* validation fail → code を再生成するか
* spec ambiguity → 実装ではなく Human に確認を上げるか
* 設計変更 → spec まで差し戻すか

のような判断です。

特に重要なのは**誰も決めていないことを検出する**ことです。

AI は答えを出すのが得意ですが、**答えを出してはいけない場面**が最も危険です。

Manager は**勝手に決めるな、決めるなら正式に決めろ**を守るために存在します。

User が最初に相談する窓口も、
この Manager Node になります。

FlowNess はAIを並べるのではなく制御できる組織を作る

ことを目的としており、
Manager / Orchestrator はその中心になります。

---

## Change Authority

Change Authority は

```text
誰が何を変更してよいか
```

を定義する概念です。

重要なのは変更できることではなく**変更してよい**ことです。

FlowNess では

* 誰が spec を更新できるか
* 誰が approval を持つか
* 誰が rollback を実行できるか
* 誰が production apply を許可できるか

を明確に定義します。

たとえば

* 実装者は code を変更できる
* spec の更新は approval が必要
* rollback は Manager 承認が必要
* production apply は Human only

のように

**責務**

と

**権限**

を分離して扱います。

Actor が Node を実行できても、
すべてを自由に変更してよいわけではありません。

特に

* 見る権限
* 変える権限
* 承認する権限

は別物です。

* 見えているから変更してよい
* 変更できるから承認してよい

ではありません。

FlowNess は全部見えている神AIを作らないのと同じように全部変えられる神AIも作りません。

Change Authority は誰が責任を持つかを明確にするために存在します。

変更には必ず

* 理由
* 記録
* 承認
* 差し戻し先

が必要です。

FlowNess において自由に変えられることよりも**正しく止められること**の方が重要です。

---

## Change Event

Change Event は

```text
正式な変更として扱う更新
```

を定義する概念です。

FlowNess では**勝手に変わるな、変わるなら正式に変われ**を原則とします。

重要なのは何が変わったかだけではなく**それを system が正式な change**として扱うかです。

たとえば

* Human が spec を追記した
* Manager が差し戻しを指示した
* Worker が code を再生成した
* Reviewer が validation fail を返した

これらはすべてArtifact Updateですが、 FlowNess では**Artifact Update のうち 再実行や判断を発生させるもの**を Change Event として扱います。

つまりただ変わったではなく**正式に状態が変わった**ことが重要です。

Change Event が発生すると

* Dependency Graph が再評価される
* retry / rollback の判断が必要になる
* Manager が routing を見直す
* 必要なら Human approval を要求する

といった制御が始まります。

Human edit も Manager 指示も
概念的には同じです。

違うのは誰がトリガーしたかであり、**正式な state change かどうか**が本質になります。

FlowNess は勝手に変わることではなく**変わるなら必ず記録され 責任を持って再実行されること**を重視します。

---

## Source of Truth

Source of Truth は

```text
どこを正として扱うか
```

を定義する概念です。

重要なのは何が正しいかではなく**どこに責任を戻すか**です。

FlowNess では**今だけ直った、次回また壊れた**を最も避けたい問題として扱います。

そのため

* 設計書だけを直した
* コードだけを手で修正した
* validation を通すためだけの場当たり対応をした

のような変更を、そのまま正とはしません。

たとえば

* spec が真実
* design は spec から再生成される
* code は design から再生成される

のであれば設計書だけを直すのではなく**spec に戻して修正する**必要があります。

逆に**この判断は spec ではなく設計層の責務である**なら、design が Source of Truth になります。

つまり**どこを直せば 未来の再実行でも消えないか**を明確にすることが重要です。

Source of Truth を定義することで

* retry
* rollback
* escalation
* controlled mutation

が正しく成立します。

FlowNess において**Artifact は記録 Source of Truth は責任の起点**です。

---

## Escalation

Escalation は

```text
誰も決めていないことを
勝手に埋めない
```

ための仕組みです。

AI は答えを出すことが得意ですが、**答えを出してはいけない場面**が最も危険です。

たとえば

* 要件に書かれていない
* 仕様の責任者が存在しない
* 複数の解釈が成立する
* business 判断が必要
* rollback の影響が大きい

のような状況ではそれっぽい答えを出すことより**止まること**の方が重要になります。

FlowNess では**勝手に決めるな、決めるなら正式に決めろ**を原則とします。

そのため、Node は

* ambiguity を検出する
* 自力で解決しない
* Manager に判断を上げる

ことを前提にします。

Manager / Orchestrator は

* retry で解決するか
* Source of Truth まで戻すか
* Human approval を要求するか

を判断します。

必要であれば**Human を呼ぶ**こと自体が正しい結果です。

Escalation は失敗ではなく**誤った自動化を止める成功**として扱います。

FlowNess は正しく答える仕組みよりも**勝手に答えない仕組み**を重視します。

---

## State

State は

```text
今どこまで進んでいて、何が確定しているか
```

を管理する概念です。

FlowNess では

**どのArtifactがどのversionで存在しているか**

と

**どのNodeがどこまで完了しているか**

を明確に追跡します。

重要なのは**今の正しい状態を知ること**です。

たとえば

* spec は v3
* design は spec v2 を元に生成されている
* code は validation fail 中
* review は pending
* rollback point は v2

のように**現在地**を把握できなければ

* retry
* rollback
* escalation
* partial rebuild

の判断はできません。

Change Event が発生したとき**何が古くなったか 何を再実行すべきか**を判断するためにも State が必要です。

特に成功したかではなく**どこで止まっているか**を正しく持つことを重視します。

AI workflow はなんとなく進んでしまうことが最も危険です。

FlowNess では

* 今どこにいて
* 次に何をすべきか
*  戻るならどこに戻るか

を明示できる状態を作ります。

State は

```text
Artifact の version 管理 + Node の進行管理 + rollback の起点
```

を統合したものです。

FlowNess において**State が見えない = 制御できていない**を意味します。

---

## Artifact

Artifact は

```text
FlowNess が管理する成果物
```

です。

単なるファイルではなく、

* 状態を持ち
* 変更され
* 依存されるもの

を指します。

たとえば

* spec.md
* design.md
* source code
* review result
* test result
* approval log
* rollback record
* decision log

などが Artifact になります。

重要なのはファイルであることではなく**その変更が system の状態を変えること**です。

Human が仕様を書き足すことも
AI が code を生成することも
Reviewer が validation 結果を返すことも

すべて**Artifact Update**として扱います。

FlowNess では

```text
成果物 = source of truth
```

です。

会話や記憶ではなく、
正式に残された Artifact を基準に再実行します。

そのため

* 誰が作ったか
* いつ更新されたか
* 何が変わったか
* なぜ変わったか

を追跡できることが重要になります。

Artifact は

**Node の output**であり

**次の Node の input**でもあります。

FlowNess はNode が仕事をし Artifact が組織の記憶になるという構造を持ちます。

---

## Dependency Graph

Dependency Graph は

```text
何が何に依存しているか
```

を定義する構造です。

FlowNess では

**1 → N**

で生まれた成果物を、 単なる複数ファイルとしてではなく

**依存を持ったまとまり**

として管理します。

たとえば**四則演算 API**という要求から

* add.md
* sub.md
* mul.md
* div.md

が生成されたとします。

このとき

```text
mul の実装には
mul.md と add.md の両方が必要
```

であれば、単に

```text
mul depends on add
```

だけでは足りません。

重要なのは

```text
mul という Node が
どの Artifact Set を入力として成立するか
```

です。

つまり

* mul.md
* add.md

を

```text
1つの依存のまとまり
```

として扱う必要があります。

mul は add の変更影響を受ける、
というより

```text
mul の責務そのものが
add を前提に成立している
```

ということです。

そのため

* add は独立して再実行できる
* mul は add + mul.md を前提に再評価される

という差が生まれます。

重要なのは**全部を毎回再生成しない**ことです。

Change Event が発生したとき**必要な Node だけ再実行する**ために Dependency Graph を使います。

たとえば

* spec 更新 → design / code / review を再実行
* add 更新 → mul を再評価
* reviewer fail → implementation のみ retry

のように**どこまで波及するか**を制御します。

これは

* make
* bazel
* gradle

のような Build System の思想に近いものです。

FlowNess は

**AI workflow**

であると同時に

**Artifact Build System**

でもあります。

Dependency Graph があることで

* retry
* rollback
* impact analysis
* partial rebuild
* human intervention の反映

が制御可能になります。

FlowNess の本質は**AIを並べることではなく依存を管理できる組織を作ること**にあります。

---

## Validation First

Validation First は

```text
生成することより、止めることを優先する
```

という考え方です。

FlowNess ではAIが正しく作ることよりも**AIが間違えた時に壊れないこと**を重視します。

現在の AI 開発では

* それっぽいコードが出る
* 一見正しそうに見える
* しかし前提が間違っている
* 誰もその判断をしていない

という事故が起こりやすく、成功することより**失敗を正しく止めること**の方が重要になります。

そのため FlowNess では

* Worker が生成する
* Reviewer が検証する
* Manager が止める
* Human が最終承認する

という構造を取ります。

**生成 ≠ 適用**を徹底し、 AI が直接 production を変更しないことを前提にします。

特に**生成する AI より、止める AI の方が重要**と考えています。

Validation は

* spec と一致しているか
* dependency を壊していないか
* rollback 可能か
* approval が必要か

を確認し、そのまま進めてよいかを判断します。

Validation fail は失敗ではありません。

壊れる前に止まれた、という成功です。

FlowNess はうまく進む仕組みではなく**危ない時にちゃんと止まる仕組み**を作ることを目的としています。

---

## Diff First

Diff First は

```text
完成品ではなく、変更差分を管理する
```

という考え方です。

FlowNess では新しく全部を作るよりも**何がどう変わったか**を明確にすることを重視します。

AI は

* それっぽく全部を書き直す
* 関係ない場所まで変えてしまう
* なぜ変わったのか説明できない

という問題を起こしやすく、全部作り直すほど制御が難しくなります。

そのため FlowNess では

**full regenerate**

よりも

**small patch**

を優先します。

たとえば

* spec の一文を修正する
* validation fail の原因部分だけを直す
* review 指摘に対応する
* dependency の影響範囲だけを再実行する

のように必要な変更だけを適用することを目指します。

重要なのは**今の状態との差分**です。

Diff が明確であれば

* review しやすい
* rollback しやすい
* approval しやすい
* 影響範囲を判断しやすい

という利点があります。

これは

* Git
* Pull Request
* Patch review

の思想に近いものです。

FlowNess では完成品を信じるのではなく**差分を確認して適用する**ことを前提にします。

AI に必要なのは全部を賢く作ることよりも**安全に少しずつ変えられること**です。

---

## Controlled Mutation

Controlled Mutation は人間が介入することではなく

```text
変更が正式な state change として扱われること
```

を重視する考え方です。

FlowNess では

**Human in the Loop**

を単なる承認ボタンとして扱いません。

本質はArtifact を正式に書き換える権限にあります。

Human は Node を実行する Actor であると同時に**Artifact Editor**として振る舞います。

たとえば

* spec に制約条件を書き足す
* design の前提を修正する
* rollback を明示的に指示する
* validation 結果に対して override を行う

これらはすべて**正式な変更**として扱われる必要があります。

重要なのは人間が触ったから例外にしないことです。

Human edit も
Manager の判断も
Worker の再生成も概念的には同じ**Artifact Update Event**です。

違うのは誰が変更したかではなく**その変更が正式に記録され 再実行対象として扱われるか**です。

そのため

* 誰が編集できるか
* 編集時に何を再実行するか
* override 権限を誰が持つか
* rollback の起点をどこに置くか

を明確に定義します。

FlowNess は人間が最後に何とかするではなく**変わるなら必ず正式に変わる**ことを前提にします。

Controlled Mutation は自由な修正ではなく**責任を持った変更管理**です。
