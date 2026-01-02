# Claude Code セットアップテンプレート

既存プロジェクトにClaude Code構成を適用するためのツール。

## クイックスタート

### 方法1: プリセットを直接適用

```bash
cd your-project

# Python プロジェクト
curl -sL https://raw.githubusercontent.com/YOUR_USER/claude-templates/main/setup.py | python3 - --preset python

# Next.js プロジェクト
curl -sL ... | python3 - --preset nextjs

# ブログ・アフィリエイトサイト
curl -sL ... | python3 - --preset blog
```

### 方法2: YAMLをカスタマイズしてから適用

```bash
# 1. プリセットをダウンロード
curl -sL https://raw.githubusercontent.com/.../presets/python.yml > claude-config.yml

# 2. 編集
vim claude-config.yml

# 3. 適用
curl -sL https://raw.githubusercontent.com/.../setup.py | python3 - claude-config.yml
```

### 方法3: ローカルで使用

```bash
# リポジトリをclone
git clone https://github.com/YOUR_USER/claude-templates.git

# 適用
cd your-project
python3 ../claude-templates/setup.py --preset python
```

## プリセット一覧

| プリセット | 用途 | スキル |
|-----------|------|--------|
| `python` | Pythonプロジェクト | review-code, quality-check, implement |
| `nextjs` | Next.js + TypeScript | review-code, quality-check, implement |
| `blog` | ブログ・アフィリエイト | article-writer, review-article |
| `base` | 最小構成 | review-code, implement |

## 生成されるファイル

```
your-project/
├── CLAUDE.md                    ← プロジェクトルール（Claude Codeが自動読み込み）
├── .claude/
│   ├── settings.local.json      ← ツール許可設定
│   └── skills/
│       └── {skill-name}/SKILL.md
└── tasks/
    └── example.md               ← タスクテンプレート
```

## YAML設定ファイルの構造

```yaml
project:
  name: "プロジェクト名"
  description: "説明"
  url: "https://..."  # 任意

rules:
  coding:
    - "ルール1"
    - "ルール2"
  禁止事項:
    - "禁止事項1"

directories:
  - src/
  - tests/

skills:
  - name: skill-name
    description: "スキルの説明"
    template: review  # skills/review.md を使用（任意）

permissions:
  - "Bash(python3:*)"
  - "WebSearch"

tasks:
  - name: example
    content: |
      # タスク内容
```

## スキルテンプレート

`skills/` ディレクトリに再利用可能なテンプレートを配置：

| ファイル | 用途 |
|----------|------|
| `review.md` | 汎用コードレビュー |
| `quality-python.md` | Python品質チェック（ruff, mypy, pytest） |
| `quality-nextjs.md` | Next.js品質チェック（biome, tsc, vitest） |
| `implement.md` | タスク実装 |
| `article-writer.md` | 記事作成 |
| `review-article.md` | 記事レビュー |

### カスタムテンプレートの追加

1. `skills/` に `my-skill.md` を作成
2. `{{name}}` と `{{description}}` プレースホルダを使用
3. YAML で `template: my-skill` を指定

## オプション

```bash
python3 setup.py --help

# 主なオプション
--preset, -p    プリセット名
--target, -t    対象ディレクトリ（デフォルト: カレント）
--list, -l      プリセット一覧を表示
--force, -f     既存ファイルを上書き
```

## 依存

```bash
pip install pyyaml
```

## 自分用にカスタマイズ

1. このリポジトリをfork
2. `presets/` に自分用のプリセットを追加
3. `skills/` にカスタムスキルを追加
4. `setup.py` の `GITHUB_BASE` を自分のリポジトリに変更
