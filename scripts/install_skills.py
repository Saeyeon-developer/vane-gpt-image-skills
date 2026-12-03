#!/usr/bin/env python3
"""Install selected repository skills without overwriting existing copies."""

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {
    "vane-portrait-gif-stickers": {
        "description": "照片转动态表情包",
        "source": ROOT,
        "items": ("SKILL.md", "agents", "references", "scripts"),
    },
    "vane-cinematic-poster": {
        "description": "电影级海报设计",
        "source": ROOT / "skills" / "vane-cinematic-poster",
        "items": ("SKILL.md", "agents", "references", "assets"),
    },
    "vane-book-cinema": {
        "description": "书页里的电影",
        "source": ROOT / "skills" / "vane-book-cinema",
        "items": ("SKILL.md", "agents", "assets"),
    },
    "wechat-red-packet-cover": {
        "description": "微信红包封面制作",
        "source": ROOT / "skills" / "wechat-red-packet-cover",
        "items": ("SKILL.md", "README.md", "LICENSE", "references", "scripts", "assets"),
    },
    "vane-pet-new-year-portrait": {
        "description": "宠物新年写真",
        "source": ROOT / "skills" / "vane-pet-new-year-portrait",
        "items": ("SKILL.md", "scripts", "evals", "assets"),
    },
    "vane-xhs-design": {
        "description": "Vane 小红书图文设计",
        "source": ROOT / "skills" / "vane-xhs-design",
        "items": ("SKILL.md", "styles"),
    },
    "versatile-cover-designer": {
        "description": "百变封面设计师",
        "source": ROOT / "skills" / "versatile-cover-designer",
        "items": ("SKILL.md", "agents", "references", "assets"),
    },
}


def install(names, destination, lang="zh"):
    # Check the whole request first: --all must not partially overwrite a copy.
    for name in names:
        target = destination / name
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"Already exists: {target}. Back it up and move it, or install only missing skills." if lang == "en" else f"已存在：{target}。请备份后移走，或只选择尚未安装的 Skill。")
        skill = SKILLS[name]
        for item in skill["items"]:
            source = skill["source"] / item
            if not source.exists():
                raise FileNotFoundError(f"Missing skill file: {source}" if lang == "en" else f"Skill 文件不完整：{source}")

    destination.mkdir(parents=True, exist_ok=True)
    for name in names:
        skill = SKILLS[name]
        target = destination / name
        target.mkdir()
        try:
            for item in skill["items"]:
                source = skill["source"] / item
                if source.is_dir():
                    shutil.copytree(source, target / item)
                else:
                    shutil.copy2(source, target / item)
        except Exception:
            shutil.rmtree(target)
            raise
        print(f"{'Installed' if lang == 'en' else '已安装'} {name} → {target}")
    print("Start a new Codex conversation and invoke the skill by its $name." if lang == "en" else "请开始新的 Codex 对话，再使用对应的 $Skill 名称。")


def main():
    parser = argparse.ArgumentParser(description="Install / 安装 Vane GPT Image Skills")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List available skills / 列出 Skill")
    group.add_argument("--all", action="store_true", help="Install all skills / 安装全部")
    group.add_argument("--skill", action="append", choices=SKILLS, help="Install a skill; repeatable / 指定 Skill，可重复")
    parser.add_argument("--destination", type=Path, default=Path.home() / ".codex" / "skills", help="Install directory / 安装目录")
    parser.add_argument("--lang", choices=("zh", "en"), default="zh", help="Output language / 输出语言")
    args = parser.parse_args()

    if args.list:
        for name, skill in SKILLS.items():
            english = {"vane-portrait-gif-stickers": "Photo-to-GIF Stickers", "vane-cinematic-poster": "Cinematic Poster Designer", "vane-book-cinema": "Books to Cinema", "wechat-red-packet-cover": "WeChat Red Packet Covers", "vane-pet-new-year-portrait": "Pet New Year Portraits", "vane-xhs-design": "Xiaohongshu / REDnote Post Designer", "versatile-cover-designer": "Versatile Cover Designer"}
            print(f"{name}  —  {english[name] if args.lang == 'en' else skill['description']}")
        return 0

    names = list(SKILLS) if args.all else list(dict.fromkeys(args.skill))
    try:
        install(names, args.destination.expanduser(), args.lang)
    except (OSError, shutil.Error) as error:
        print(f"{'Installation failed: ' if args.lang == 'en' else '安装未完成：'}{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
