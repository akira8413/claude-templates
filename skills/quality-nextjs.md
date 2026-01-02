---
name: {{name}}
description: {{description}}
---

# Next.js 品質チェック

コードの品質をチェックし、問題があれば修正します。

## 使い方

```
/{{name}} [対象パス]
```

## チェック項目

### 1. Lint + フォーマット（biome）

```bash
npx @biomejs/biome check --apply .
```

または ESLint + Prettier:

```bash
npx eslint . --fix
npx prettier --write .
```

### 2. 型検査（TypeScript）

```bash
npx tsc --noEmit
```

### 3. テスト（vitest / jest）

```bash
npm test
# or
npx vitest run
```

### 4. ビルド確認

```bash
npm run build
```

## 出力形式

```markdown
## 品質チェック結果

| 項目 | 結果 |
|------|------|
| Lint | ✓ / ✗ |
| 型検査 | ✓ / ✗ |
| テスト | ✓ / ✗ |
| ビルド | ✓ / ✗ |

### 詳細
- [問題があれば記載]
```

## ループ実行

すべてのチェックがパスするまで修正→再チェックを繰り返してください。
