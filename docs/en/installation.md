🌐 [简体中文](../installation.md) | **English** · [← Collection home](../../README.en.md)

# 🚀 Install Vane GPT Image Skills

Install all seven skills or select the ones you want. These instructions are for Codex on macOS or Linux with Git and Python 3. The installer defaults to `~/.codex/skills/`; it does not install image-generation tools, Pillow, FFmpeg or other optional dependencies.

## 1. Get the collection

```bash
git clone https://github.com/VaneAi888/vane-gpt-image-skills.git
cd vane-gpt-image-skills
```

If you already cloned the repository, use that folder rather than cloning over it. If you already installed skills, use the [update guide](updating.md) instead of reinstalling over them.

## 2. Install skills

List available skills in English:

```bash
python3 scripts/install_skills.py --list --lang en
```

Install everything:

```bash
python3 scripts/install_skills.py --all --lang en
```

Or install one skill (replace the name with one from the table):

```bash
python3 scripts/install_skills.py --skill vane-portrait-gif-stickers --lang en
```

| Skill | Invocation name |
| --- | --- |
| [Photo-to-GIF Stickers](portrait-gif-stickers.md) | `$vane-portrait-gif-stickers` |
| [Cinematic Poster Designer](vane-cinematic-poster.md) | `$vane-cinematic-poster` |
| [Books to Cinema](vane-book-cinema.md) | `$vane-book-cinema` |
| [WeChat Red Packet Covers](wechat-red-packet-cover.md) | `$wechat-red-packet-cover` |
| [Pet New Year Portraits](vane-pet-new-year-portrait.md) | `$vane-pet-new-year-portrait` |
| [Xiaohongshu / REDnote Post Designer](vane-xhs-design.md) | `$vane-xhs-design` |
| [Versatile Cover Designer](versatile-cover-designer.md) | `$versatile-cover-designer` |

**Existing skills are never overwritten by the installer.** With `--all`, it checks all destinations before copying and stops if any already exist. To install only something new, use `--skill`. To replace an existing installation, first back it up and move it, or use the [update guide](updating.md).

`--lang en` changes installer messages; it does not install separate English copies. `--lang zh` or omitting the flag uses Chinese messages. Start a new Codex conversation, attach any required reference images and use the invocation name. The skills follow the language you request, or the conversation language by default.

## 3. Check your tools

Generating or editing images requires a compatible image tool that can access the necessary references. Animated GIF production may also require Pillow, FFmpeg or other tools. Text, subject consistency, transparency, animation and output dimensions should be checked in the actual result.
