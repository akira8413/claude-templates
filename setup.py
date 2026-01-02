#!/usr/bin/env python3
"""
Claude Code プロジェクトセットアップ

使い方:
    # プリセットを適用
    curl -sL https://raw.githubusercontent.com/USER/claude-templates/main/setup.py | python3 - --preset python

    # ローカルYAMLを使用
    python3 setup.py my-config.yml

    # プリセットをダウンロードして編集
    curl -sL .../presets/python.yml > config.yml
    python3 setup.py config.yml
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAMLが必要です: pip install pyyaml")
    sys.exit(1)


# GitHubリポジトリのベースURL（自分のリポジトリに変更）
GITHUB_BASE = "https://raw.githubusercontent.com/akira8413/claude-templates/main"


def fetch_url(url: str) -> str:
    """URLからコンテンツを取得"""
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return response.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        sys.exit(1)


def load_config(source: str, github_base: str) -> dict:
    """設定を読み込む（ローカルファイル or プリセット名）"""
    # プリセット名の場合はGitHubから取得
    if not source.endswith(".yml") and not source.endswith(".yaml"):
        url = f"{github_base}/presets/{source}.yml"
        print(f"  Fetching preset: {url}")
        content = fetch_url(url)
        return yaml.safe_load(content)

    # ローカルファイル
    path = Path(source)
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    print(f"ファイルが見つかりません: {source}")
    sys.exit(1)


def fetch_template(template_type: str, template_name: str, github_base: str) -> str | None:
    """テンプレートを取得（skills, agents, commands）"""
    url = f"{github_base}/{template_type}/{template_name}.md"
    try:
        return fetch_url(url)
    except Exception:
        return None


def fetch_skill_template(template_name: str, github_base: str) -> str | None:
    """スキルテンプレートを取得（後方互換）"""
    return fetch_template("skills", template_name, github_base)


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

    # カスタムセクション
    if config.get("custom_sections"):
        for section in config["custom_sections"]:
            content += f"\n## {section['title']}\n\n{section['content']}\n"

    claude_md_path = target / "CLAUDE.md"
    if claude_md_path.exists():
        print(f"  [skip] CLAUDE.md already exists (use --force to overwrite)")
        return

    claude_md_path.write_text(content, encoding="utf-8")
    print(f"  [created] CLAUDE.md")


def create_settings(config: dict, target: Path) -> None:
    """settings.local.json を生成"""
    claude_dir = target / ".claude"
    claude_dir.mkdir(parents=True, exist_ok=True)

    permissions = config.get("permissions", [])
    skills = config.get("skills", [])

    # スキルの許可を追加
    for skill in skills:
        perm = f"Skill({skill['name']})"
        if perm not in permissions:
            permissions.append(perm)

    settings_path = claude_dir / "settings.local.json"

    # 既存の設定があればマージ
    if settings_path.exists():
        with open(settings_path, encoding="utf-8") as f:
            existing = json.load(f)
        existing_perms = existing.get("permissions", {}).get("allow", [])
        for perm in permissions:
            if perm not in existing_perms:
                existing_perms.append(perm)
        existing["permissions"]["allow"] = existing_perms
        settings = existing
        print(f"  [merged] .claude/settings.local.json")
    else:
        settings = {"permissions": {"allow": permissions}}
        print(f"  [created] .claude/settings.local.json")

    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")


def create_skills(config: dict, target: Path, github_base: str) -> None:
    """スキルファイルを生成"""
    skills = config.get("skills", [])
    skills_dir = target / ".claude" / "skills"

    for skill in skills:
        skill_path = skills_dir / skill["name"]
        skill_file = skill_path / "SKILL.md"

        if skill_file.exists():
            print(f"  [skip] .claude/skills/{skill['name']}/SKILL.md already exists")
            continue

        skill_path.mkdir(parents=True, exist_ok=True)

        # テンプレートを取得
        template_name = skill.get("template")
        content = None

        if template_name:
            content = fetch_skill_template(template_name, github_base)
            if content:
                content = content.replace("{{name}}", skill["name"])
                content = content.replace("{{description}}", skill["description"])

        if not content:
            # デフォルトテンプレート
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

        skill_file.write_text(content, encoding="utf-8")
        print(f"  [created] .claude/skills/{skill['name']}/SKILL.md")


def create_agents(config: dict, target: Path, github_base: str) -> None:
    """エージェントファイルを生成"""
    agents = config.get("agents", [])
    if not agents:
        return

    agents_dir = target / ".claude" / "agents"
    agents_dir.mkdir(parents=True, exist_ok=True)

    for agent in agents:
        agent_file = agents_dir / f"{agent['name']}.md"

        if agent_file.exists():
            print(f"  [skip] .claude/agents/{agent['name']}.md already exists")
            continue

        # テンプレートを取得
        template_name = agent.get("template")
        content = None

        if template_name:
            content = fetch_template("agents", template_name, github_base)
            if content:
                content = content.replace("{{name}}", agent["name"])
                content = content.replace("{{description}}", agent["description"])

        if not content:
            # デフォルトテンプレート
            tools_line = f"tools: {agent['tools']}\n" if agent.get("tools") else ""
            model = agent.get("model", "sonnet")
            content = f"""---
name: {agent['name']}
description: {agent['description']}
{tools_line}model: {model}
---

{agent.get('prompt', agent['description'])}
"""

        agent_file.write_text(content, encoding="utf-8")
        print(f"  [created] .claude/agents/{agent['name']}.md")


def create_commands(config: dict, target: Path, github_base: str) -> None:
    """コマンドファイルを生成"""
    commands = config.get("commands", [])
    if not commands:
        return

    commands_dir = target / ".claude" / "commands"
    commands_dir.mkdir(parents=True, exist_ok=True)

    for cmd in commands:
        cmd_file = commands_dir / f"{cmd['name']}.md"

        if cmd_file.exists():
            print(f"  [skip] .claude/commands/{cmd['name']}.md already exists")
            continue

        # テンプレートを取得
        template_name = cmd.get("template")
        content = None

        if template_name:
            content = fetch_template("commands", template_name, github_base)
            if content:
                content = content.replace("{{name}}", cmd["name"])
                content = content.replace("{{description}}", cmd["description"])

        if not content:
            # デフォルトテンプレート
            content = f"""---
name: {cmd['name']}
description: {cmd['description']}
---

# {cmd['name']}

{cmd.get('prompt', cmd['description'])}
"""

        cmd_file.write_text(content, encoding="utf-8")
        print(f"  [created] .claude/commands/{cmd['name']}.md")


def create_directories(config: dict, target: Path) -> None:
    """ディレクトリ構造を生成"""
    directories = config.get("directories", [])
    for dir_path in directories:
        full_path = target / dir_path
        if not full_path.exists():
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"  [created] {dir_path}")


def create_tasks(config: dict, target: Path) -> None:
    """タスクファイルを生成"""
    tasks = config.get("tasks", [])
    if not tasks:
        return

    tasks_dir = target / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)

    for task in tasks:
        task_path = tasks_dir / f"{task['name']}.md"
        if task_path.exists():
            print(f"  [skip] tasks/{task['name']}.md already exists")
            continue
        task_path.write_text(task["content"], encoding="utf-8")
        print(f"  [created] tasks/{task['name']}.md")


def list_presets(github_base: str) -> None:
    """利用可能なプリセットを表示"""
    presets = ["python", "nextjs", "blog", "base"]
    print("\n利用可能なプリセット:\n")
    for p in presets:
        print(f"  - {p}")
    print(f"\n使用例: python3 setup.py --preset python")


def main():
    parser = argparse.ArgumentParser(
        description="Claude Code プロジェクトセットアップ",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
例:
  python3 setup.py --preset python          # プリセットを適用
  python3 setup.py my-config.yml            # ローカルYAMLを使用
  python3 setup.py --list                   # プリセット一覧
        """,
    )
    parser.add_argument("config", nargs="?", help="設定ファイル (YAML) またはプリセット名")
    parser.add_argument("--preset", "-p", help="プリセット名 (python, nextjs, blog, base)")
    parser.add_argument("--target", "-t", type=Path, default=Path("."), help="対象ディレクトリ")
    parser.add_argument("--list", "-l", action="store_true", help="プリセット一覧を表示")
    parser.add_argument("--github", default=GITHUB_BASE, help="GitHubベースURL")
    parser.add_argument("--force", "-f", action="store_true", help="既存ファイルを上書き")

    args = parser.parse_args()

    if args.list:
        list_presets(args.github)
        return

    source = args.preset or args.config
    if not source:
        parser.print_help()
        print("\nエラー: 設定ファイルまたは --preset を指定してください")
        sys.exit(1)

    target = args.target.resolve()

    print(f"\n{'='*50}")
    print(f"Claude Code セットアップ")
    print(f"{'='*50}")
    print(f"対象: {target}\n")

    config = load_config(source, args.github)

    print("[1/7] ディレクトリ作成")
    create_directories(config, target)

    print("\n[2/7] CLAUDE.md")
    create_claude_md(config, target)

    print("\n[3/7] settings.local.json")
    create_settings(config, target)

    print("\n[4/7] スキル")
    create_skills(config, target, args.github)

    print("\n[5/7] エージェント")
    create_agents(config, target, args.github)

    print("\n[6/7] コマンド")
    create_commands(config, target, args.github)

    print("\n[7/7] タスクテンプレート")
    create_tasks(config, target)

    print(f"\n{'='*50}")
    print("完了！")
    print(f"{'='*50}")
    print(f"\n次のステップ:")
    print(f"  cd {target}")
    print(f"  claude")
    print(f"  /help  # スキル一覧を確認\n")


if __name__ == "__main__":
    main()
