#!/usr/bin/env python3
"""Generate or edit one image through the Codex Claude Code plugin (Codex built-in image_gen).

Usage:
  codex_image.py --prompt-file p.md --out v1.png [--ref PATH=ROLE ...]
  codex_image.py --edit v1.png --prompt-file fix.md --out v2.png [--ref PATH=ROLE ...]

The prompt is passed verbatim; Codex is told not to rewrite it and to make exactly one
image_gen call. The generated file is copied to --out (never overwritten).
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

CODEX_HOME = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
PLUGIN_GLOB = str(Path.home() / ".claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs")


def version_key(path):
    ver = Path(path).parents[1].name
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", ver))


def find_companion():
    found = sorted(glob.glob(PLUGIN_GLOB), key=version_key)
    if not found:
        sys.exit("Codex plugin not found. Install the openai-codex plugin and run /codex:setup.")
    return found[-1]


def parse_ref(spec):
    path, sep, role = spec.partition("=")
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        sys.exit(f"Reference image not found: {p}")
    return p, (role.strip() if sep else "reference image")


def unique(path):
    if not path.exists():
        return path
    for i in range(2, 1000):
        cand = path.with_name(f"{path.stem}-{i}{path.suffix}")
        if not cand.exists():
            return cand
    sys.exit(f"Too many existing files like {path}")


def build_instructions(prompt, refs, edit, out):
    lines = [
        "You are an image-generation executor for a designer. Follow these rules exactly:",
        "- Use ONLY your built-in image_gen tool (imagegen skill, default built-in mode).",
        "- Do NOT draw with code, SVG, HTML, canvas or PIL. Do NOT use the CLI/API fallback.",
        "- Do NOT rewrite, shorten, translate or 'improve' the prompt below. Pass it to image_gen as written.",
        "- Make exactly ONE image_gen call. Landscape output.",
    ]
    if refs or edit:
        lines.append("- First load each image below with view_image so it is in context, then use it in its stated role:")
        if edit:
            lines.append(f"  * {edit} — EDIT TARGET: edit this image; preserve everything the prompt does not ask to change.")
        for p, role in refs:
            lines.append(f"  * {p} — {role}")
    lines += [
        f"- After generation, copy the generated file to: {out}",
        "  (create parent folders if needed; do not overwrite other files).",
        f"- Your final line must be exactly: SAVED: {out}",
        "- Do nothing else: no other files, no commentary beyond one short line.",
        "",
        "<<<IMAGE PROMPT",
        prompt.strip(),
        "IMAGE PROMPT>>>",
    ]
    return "\n".join(lines) + "\n"


def newest_generated(since):
    root = CODEX_HOME / "generated_images"
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
    files = [p for p in files if p.stat().st_mtime >= since]
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt-file", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--ref", action="append", default=[], help="PATH=ROLE, repeatable")
    ap.add_argument("--edit", type=Path, help="Existing image to edit")
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    prompt = args.prompt_file.read_text(encoding="utf-8")
    refs = [parse_ref(r) for r in args.ref]
    edit = None
    if args.edit:
        edit = args.edit.expanduser().resolve()
        if not edit.is_file():
            sys.exit(f"Edit target not found: {edit}")
    out = unique(args.out.expanduser().resolve())
    out.parent.mkdir(parents=True, exist_ok=True)

    task_file = out.with_name(out.stem + ".codex-task.md")
    task_file.write_text(build_instructions(prompt, refs, edit, out), encoding="utf-8")

    companion = find_companion()
    cmd = ["node", companion, "task", "--write", "--prompt-file", str(task_file)]
    started = time.time() - 2
    print(f"[daemun] Codex generating -> {out}", flush=True)
    try:
        proc = subprocess.run(cmd, cwd=str(out.parent), capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=args.timeout)
    except subprocess.TimeoutExpired:
        sys.exit(f"Codex timed out after {args.timeout}s")
    log = (proc.stdout or "") + (proc.stderr or "")
    out.with_name(out.stem + ".codex-log.txt").write_text(log, encoding="utf-8")

    if not out.exists():
        # Fallback: Codex generated but did not copy; take the newest generated image.
        gen = newest_generated(started)
        if gen:
            shutil.copy2(gen, out)
            print(f"[daemun] copied from {gen}")
    if not out.exists():
        print(log[-3000:], file=sys.stderr)
        sys.exit(f"No image produced (exit {proc.returncode}). Full log: {out.stem}.codex-log.txt")

    try:
        from PIL import Image
        with Image.open(out) as im:
            size = f"{im.width}x{im.height}"
    except Exception:
        size = "unknown size"
    print(f"SAVED: {out} ({size}, {time.time() - started:.0f}s)")


if __name__ == "__main__":
    main()
