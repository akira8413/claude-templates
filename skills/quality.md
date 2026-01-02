---
name: {{name}}
description: {{description}}
---

# 品質チェックスキル

コードの品質をチェックし、問題があれば修正します。

## 使い方

```
/{{name}} [対象パス]
```

## チェック項目

### 1. Lint

```bash
# Python
uvx ruff check . --fix

# JavaScript/TypeScript
npx biome check --apply .
```

### 2. 型検査

```bash
# Python
uvx mypy . --install-types --non-interactive

# TypeScript
npx tsc --noEmit
```

### 3. テスト

```bash
# Python
pytest

# JavaScript
npm test
```

## 出力形式

```markdown
## 品質チェック結果

### Lint: ✓ / ✗
### 型検査: ✓ / ✗
### テスト: ✓ / ✗

### 詳細
- 問題点があれば記載
```

## ループ実行

すべてのチェックがパスするまで繰り返し実行してください。
