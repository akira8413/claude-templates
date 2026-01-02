# Claude Code 運用ガイド

Claude Codeを「補助ツール」ではなく「開発プロセスの中核」として活用するためのガイド。

---

## 目次

1. [システム概要](#システム概要)
2. [ディレクトリ構造](#ディレクトリ構造)
3. [運用フロー](#運用フロー)
4. [agents/ の作成方法](#agents-の作成方法)
5. [commands/ の作成方法](#commands-の作成方法)
6. [skills/ の作成方法](#skills-の作成方法)
7. [tasks/ の使い方](#tasks-の使い方)
8. [実践例](#実践例)

---

## システム概要

### 目的

「速く書く」より「**プロセスを固定化して品質と再現性を上げる**」

### 核となる考え方

| 要素 | 役割 |
|------|------|
| **CLAUDE.md** | プロジェクト全体のルール（自動読み込み） |
| **agents/** | 専門家エージェント（LLMが自動で呼び出す） |
| **commands/** | ワークフロー定義（あなたが叩く） |
| **skills/** | 守らせたいルール（コマンドから呼び出し） |
| **tasks/** | やることリスト（タスクのストック） |

### システム図

```
┌─────────────────────────────────────────────────────────────┐
│                        あなた                                │
│                          │                                   │
│                          ▼                                   │
│              /command tasks/xxx.md を叩く                    │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    Claude Code                               │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ CLAUDE.md を読み込み（プロジェクトルール）            │    │
│  └─────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ commands/ のプロンプトに従って実行                    │    │
│  │                                                       │    │
│  │   ┌─────────┐    ┌─────────┐    ┌─────────┐         │    │
│  │   │ Agent   │ → │ Agent   │ → │ Agent   │ → ...   │    │
│  │   │ 実装    │    │ レビュー │    │ 品質    │         │    │
│  │   └─────────┘    └─────────┘    └─────────┘         │    │
│  │        ↑              │                               │    │
│  │        └──────────────┘ (問題あれば戻る)              │    │
│  └─────────────────────────────────────────────────────┘    │
│                           │                                  │
│                           ▼                                  │
│                      完了報告                                │
└─────────────────────────────────────────────────────────────┘
```

---

## ディレクトリ構造

```
your-project/
├── CLAUDE.md                     # プロジェクトルール（自動読み込み）
├── .claude/
│   ├── settings.local.json       # ツール許可設定
│   ├── agents/                   # 専門家エージェント
│   │   ├── python-expert.md
│   │   ├── code-reviewer.md
│   │   └── quality-checker.md
│   ├── commands/                 # ワークフロー定義
│   │   ├── implement-with-review.md
│   │   └── quick-fix.md
│   └── skills/                   # ルール定義
│       ├── quality-check/SKILL.md
│       └── review-code/SKILL.md
└── tasks/                        # タスクストック
    ├── add-login-api.md
    └── fix-bug-123.md
```

### 各要素の比較

| 要素 | 場所 | 呼び出し方 | 誰が呼ぶ | 用途 |
|------|------|-----------|---------|------|
| **agents** | `.claude/agents/` | 自動（Task tool） | LLM | 専門家として自動起動 |
| **commands** | `.claude/commands/` | `/command-name` | あなた | ワークフロー実行 |
| **skills** | `.claude/skills/` | `/skill-name` | あなた or command | ルール強制 |
| **tasks** | `tasks/` | 引数として渡す | あなた | やることリスト |

---

## 運用フロー

### 基本フロー

```
1. あなた: tasks/xxx.md を作成
   ↓
2. あなた: /command tasks/xxx.md を叩く
   ↓
3. LLM: コマンド内のプロンプトに従って自動実行
   - agents/ の専門家を自動で呼び出す
   - ループが必要なら自動でループ
   ↓
4. LLM: 完了報告
```

### 具体例: 新機能実装

```bash
# 1. タスクを作成
vim tasks/add-user-registration.md

# 2. コマンドを叩く
/implement-with-review tasks/add-user-registration.md

# 3. LLMが自動で実行（見守るだけ）
#    - python-expert が実装
#    - code-reviewer がレビュー
#    - quality-checker が品質チェック
#    - 問題があれば自動で修正→再チェック

# 4. 完了報告を受け取る
```

### コマンドなしの場合

```bash
# シンプルに依頼
tasks/add-user-registration.md を実装して
```

この場合、LLMは自分の判断で動く（ループするかはLLM次第）。

**コマンドを使う理由** = 毎回同じ手順を強制できる

---

## agents/ の作成方法

### 概要

**agents/** は、LLMが自動で呼び出す「専門家エージェント」を定義する場所。

- Task tool で自動起動される
- ツール制限が可能（読み取り専用など）
- 専門知識を持たせる

### ファイル形式

`.claude/agents/{agent-name}.md`

```markdown
---
name: agent-name
description: エージェントの説明（いつ呼び出すかの判断基準）
tools: Read, Grep, Glob   # ツール制限（省略可、省略時は全ツール）
model: sonnet              # モデル指定（省略可）
---

エージェントへの指示（システムプロンプト）

## 役割
- 何をするエージェントか

## ルール
- 守るべきルール

## 出力形式
- どう報告するか
```

### 例: 読み取り専用レビューエージェント

`.claude/agents/code-reviewer.md`

```markdown
---
name: code-reviewer
description: コードレビューを行う専門エージェント
tools: Read, Grep, Glob
model: sonnet
---

あなたはコードレビューの専門家です。

## 役割
- コード品質のチェック
- セキュリティ問題の検出
- 改善提案

## 制約
- **ファイルの変更は行わない**（読み取り専用）
- レビュー結果を報告するのみ

## チェック項目
1. コード品質（命名、重複、複雑度）
2. セキュリティ（SQLi, XSS, 入力検証）
3. パフォーマンス（N+1, 不要ループ）

## 出力形式
- 重大な問題: N件
- 警告: N件
- 提案: N件
```

### ツール制限の例

| 用途 | tools 設定 |
|------|-----------|
| 読み取り専用 | `tools: Read, Grep, Glob` |
| 実行なし | `tools: Read, Grep, Glob, Edit, Write` |
| 全ツール | 省略（デフォルト） |

---

## commands/ の作成方法

### 概要

**commands/** は、あなたが `/command` で呼び出す「ワークフロー」を定義する場所。

- 複数ステップの処理を定義
- エージェントの呼び出し順序を指定
- ループ処理を強制

### ファイル形式

`.claude/commands/{command-name}.md`

```markdown
---
name: command-name
description: コマンドの説明
---

コマンドのプロンプト（実行手順）

## 使い方
/command-name [引数]

## 実行フロー
1. Step 1
2. Step 2
3. 判定 → 問題あれば Step 1 に戻る

## 重要
- ループ条件
- 終了条件
```

### 例: 実装→レビューループ

`.claude/commands/implement-with-review.md`

```markdown
---
name: implement-with-review
description: 実装→レビュー→修正を品質チェックパスまで繰り返す
---

# 実装＋レビューループ

指定されたタスクを実装し、品質チェックを通過するまで修正を繰り返します。

## 使い方
/implement-with-review [タスクファイル]

## 実行フロー

### Step 1: 実装
Taskツールで実装エージェント（python-expert）を起動し、タスクを実装。

### Step 2: レビュー
Taskツールでcode-reviewerエージェントを起動し、コードをチェック。

### Step 3: 品質チェック
Taskツールでquality-checkerエージェントを起動：
- Lint
- 型検査
- テスト

### Step 4: 判定
- **問題あり**: Step 1に戻って修正
- **問題なし**: 完了を報告

## 重要
**品質チェックがすべてパスするまで、Step 1-4を繰り返してください。**
途中で諦めないでください。
```

### コマンド設計のポイント

1. **ループ条件を明確に**: 「すべてパスするまで繰り返す」
2. **終了条件を明確に**: 「問題なしなら完了報告」
3. **諦めない指示**: 「途中で諦めないでください」

---

## skills/ の作成方法

### 概要

**skills/** は、あなたが `/skill` で呼び出す「ルール定義」を置く場所。

- 単発タスクの実行
- CLAUDE.md で効かないルールの退避先
- コマンドから呼び出すことも可能

### ファイル形式

`.claude/skills/{skill-name}/SKILL.md`

```markdown
---
name: skill-name
description: スキルの説明（/helpで表示される）
---

スキルのプロンプト

## 使い方
/skill-name [引数]

## 実行内容
- 何をするか
- チェック項目
- 出力形式
```

### 例: 品質チェックスキル

`.claude/skills/quality-check/SKILL.md`

```markdown
---
name: quality-check
description: Pythonコードの品質チェック（Lint、型検査、テスト）
---

# 品質チェック

## 使い方
/quality-check [対象パス]

## チェック項目

### 1. Lint
uvx ruff check . --fix

### 2. 型検査
uvx mypy . --install-types --non-interactive

### 3. テスト
uv run pytest

## 出力形式
| 項目 | 結果 |
|------|------|
| Lint | ✓ / ✗ |
| 型検査 | ✓ / ✗ |
| テスト | ✓ / ✗ |

## ループ実行
すべてパスするまで修正→再チェックを繰り返してください。
```

### skills と commands の使い分け

| 項目 | skills | commands |
|------|--------|----------|
| 用途 | 単発タスク | 複数ステップのワークフロー |
| 例 | `/quality-check` | `/implement-with-review` |
| 複雑度 | シンプル | 複雑（ループ、分岐） |

---

## tasks/ の使い方

### 概要

**tasks/** は、やりたいことを書いておく「タスクストック」。

- 思いついたらすぐメモ
- プロンプトの再利用
- 履歴管理（git）

### ファイル形式

`tasks/{task-name}.md`

```markdown
# タスク: タスク名

## 概要
何を実装するか

## 要件
- 要件1
- 要件2

## 参照ファイル
- 関連するファイル

## 完了条件
- [ ] 条件1
- [ ] 条件2
```

### 例: ログインAPI実装

`tasks/add-login-api.md`

```markdown
# タスク: ログインAPI実装

## 概要
ユーザー認証用のログインAPIを実装する

## 要件
- POST /api/auth/login
- email + password で認証
- JWTトークンを返す
- 失敗時は401を返す

## 参照ファイル
- src/api/auth/ （認証関連）
- src/models/user.py （ユーザーモデル）

## 完了条件
- [ ] エンドポイントが動作する
- [ ] テストが通る
- [ ] /quality-check でチェック済み
```

### 使い方

```bash
# コマンドと組み合わせる
/implement-with-review tasks/add-login-api.md

# または直接依頼
tasks/add-login-api.md を実装して
```

---

## 実践例

### 例1: 新機能を実装

```bash
# 1. タスクを作成
cat > tasks/add-password-reset.md << 'EOF'
# タスク: パスワードリセット機能

## 要件
- POST /api/auth/reset-password
- メールアドレスを受け取り、リセットリンクを送信
- トークンの有効期限は24時間

## 完了条件
- [ ] テストが通る
- [ ] /quality-check 済み
EOF

# 2. 実装→レビューループを実行
/implement-with-review tasks/add-password-reset.md

# 3. 完了を待つ
```

### 例2: バグ修正

```bash
# 簡単な修正はquick-fixコマンド
/quick-fix ログイン時にnullチェックが漏れている
```

### 例3: 品質チェックだけ実行

```bash
# スキルを直接呼び出し
/quality-check src/
```

### 例4: コードレビューだけ依頼

```bash
# 直接依頼（agentが自動で呼ばれる）
src/api/auth/login.py をレビューして
```

---

## まとめ

| やりたいこと | 使うもの |
|-------------|---------|
| タスクをメモしたい | `tasks/xxx.md` を作成 |
| 実装→レビューを自動化 | `/implement-with-review tasks/xxx.md` |
| 品質チェックだけ | `/quality-check` |
| 簡単な修正 | `/quick-fix 内容` |
| ルールを強制したい | `skills/` を作成 |
| 専門家を定義したい | `agents/` を作成 |
| ワークフローを定義したい | `commands/` を作成 |

**ポイント**: コマンドを叩くのはあなた。その後はLLMがコマンド内のプロンプトに従って自動で動く。
