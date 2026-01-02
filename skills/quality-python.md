---
name: {{name}}
description: {{description}}
---

# Python 品質チェック

コードの品質をチェックし、問題があれば修正します。

## 使い方

```
/{{name}} [対象パス]
```

## チェック項目

### 1. Lint + フォーマット（ruff）

```bash
uvx ruff check . --fix
uvx ruff format .
```

### 2. 型検査（mypy）

```bash
uvx mypy . --install-types --non-interactive
```

### 3. テスト（pytest）

```bash
uv run pytest
```

### 4. セキュリティ（任意）

```bash
uvx bandit -r src/
uvx pip-audit
```

## 出力形式

```markdown
## 品質チェック結果

| 項目 | 結果 |
|------|------|
| Lint | ✓ / ✗ |
| Format | ✓ / ✗ |
| 型検査 | ✓ / ✗ |
| テスト | ✓ / ✗ |

### 詳細
- [問題があれば記載]
```

## ループ実行

すべてのチェックがパスするまで修正→再チェックを繰り返してください。
