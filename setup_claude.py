#!/usr/bin/env python3
"""
Claude Code プロジェクトセットアップスクリプト

使い方:
    python setup_claude.py config.yml [--target /path/to/project]
"""

import argparse
import json
from pathlib import Path

import yaml


def load_config(config_path: Path) -> dict:
    """YAML設定ファイルを読み込む"""
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def create_claude_md(config: dict, target: Path) -> None:
    """CLAUDE.md を生成"""
    project = config.get("project", {})
    rules = config.get("rules", {})

    content = f"""# CLAUDE.md - プロジェクトルール

## プロジェクト概要

- **名前**: {project.get('name', 'プロジェクト名')}
- **説明**: {project.get('description', '')}
"""

    if project.get("url"):
        content += f"- **URL**: {project['url']}\n"

    # コーディングルール
    if rules.get("coding"):
        content += "\n## コーディングルール\n\n"
        for rule in rules["coding"]:
            content += f"- {rule}\n"

    # 禁止事項
    if rules.get("禁止事項"):
        content += "\n## 禁止事項\n\n"
        for rule in rules["禁止事項"]:
            content += f"- {rule}\n"

    # スキル一覧
    skills = config.get("skills", [])
    if skills:
        content += "\n## 使用スキル\n\n"
        for skill in skills:
            content += f"- `/{skill['name']}` - {skill['description']}\n"

    (target / "CLAUDE.md").write_text(content, encoding="utf-8")
    print(f"  Created: CLAUDE.md")


def create_settings(config: dict, target: Path) -> None:
    """settings.local.json を生成"""
    claude_dir = target / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)

    permissions = config.get("permissions", [])
    skills = config.get("skills", [])

    # スキルの許可を追加
    for skill in skills:
        permissions.append(f"Skill({skill['name']})")

    settings = {"permissions": {"allow": permissions}}

    settings_path = claude_dir / "settings.local.json"
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)

    print(f"  Created: .claude/settings.local.json")


def create_skills(config: dict, target: Path, templates_dir: Path) -> None:
    """スキルファイルを生成"""
    skills = config.get("skills", [])
    skills_dir = target / ".claude" / "skills"

    for skill in skills:
        skill_path = skills_dir / skill["name"]
        skill_path.mkdir(parents=True, exist_ok=True)

        # テンプレートがあれば使用、なければデフォルト生成
        template_name = skill.get("template")
        template_file = templates_dir / "skills" / f"{template_name}.md" if template_name else None

        if template_file and template_file.exists():
            content = template_file.read_text(encoding="utf-8")
            # プレースホルダを置換
            content = content.replace("{{name}}", skill["name"])
            content = content.replace("{{description}}", skill["description"])
        else:
            content = f"""---
name: {skill['name']}
description: {skill['description']}
---

# {skill['name']}

{skill['description']}

## 使い方

```
/{skill['name']} [引数]
```

## 実行内容

ここにスキルの詳細を記述してください。
"""

        (skill_path / "SKILL.md").write_text(content, encoding="utf-8")
        print(f"  Created: .claude/skills/{skill['name']}/SKILL.md")


def create_directories(config: dict, target: Path) -> None:
    """ディレクトリ構造を生成"""
    directories = config.get("directories", [])
    for dir_path in directories:
        (target / dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  Created: {dir_path}")


def create_tasks(config: dict, target: Path) -> None:
    """タスクファイルを生成"""
    tasks = config.get("tasks", [])
    tasks_dir = target / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)

    for task in tasks:
        task_path = tasks_dir / f"{task['name']}.md"
        task_path.write_text(task["content"], encoding="utf-8")
        print(f"  Created: tasks/{task['name']}.md")


def main():
    parser = argparse.ArgumentParser(description="Claude Code プロジェクトセットアップ")
    parser.add_argument("config", type=Path, help="設定ファイル (YAML)")
    parser.add_argument("--target", type=Path, default=Path("."), help="対象ディレクトリ")
    args = parser.parse_args()

    config = load_config(args.config)
    target = args.target.resolve()
    templates_dir = args.config.parent

    print(f"\nClaude Code セットアップ: {target}\n")

    create_directories(config, target)
    create_claude_md(config, target)
    create_settings(config, target)
    create_skills(config, target, templates_dir)
    create_tasks(config, target)

    print(f"\n完了！")
    print(f"次のステップ:")
    print(f"  1. cd {target}")
    print(f"  2. claude  # Claude Codeを起動")
    print(f"  3. /help   # スキル一覧を確認")


if __name__ == "__main__":
    main()
