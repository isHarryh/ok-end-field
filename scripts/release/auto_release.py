#!/usr/bin/env python3
"""自动递增并发布版本 tag。"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NEXT_TAG_SCRIPT = ROOT / ".agents/skills/deploy/scripts/next_tag.py"


def _load_next_tag():
    module_name = "ok_ef_next_tag"
    module = sys.modules.get(module_name)
    if module is not None:
        return module
    spec = importlib.util.spec_from_file_location(module_name, NEXT_TAG_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"无法加载版本计算脚本: {NEXT_TAG_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def next_tag() -> str:
    result = run_git("tag", "-l")
    if result.returncode != 0:
        raise RuntimeError(f"获取标签失败: {result.stderr.strip() or result.returncode}")
    tags = [tag.strip() for tag in result.stdout.splitlines() if tag.strip()]
    print(f"✓ 找到 {len(tags)} 个标签")
    try:
        return _load_next_tag().next_tag("release", tags)
    except ValueError:
        return "v0.0.1"


def check_git_status() -> bool:
    result = run_git("status", "--porcelain")
    if result.returncode != 0:
        print(f"✗ 检查 git 状态失败: {result.stderr.strip()}")
        return False
    if not result.stdout.strip():
        return True
    print("⚠ 警告：工作区有未提交的更改")
    print(result.stdout)
    return input("是否继续？(y/N): ").strip().lower() == "y"


def latest_commit_message() -> str:
    result = run_git("log", "-1", "--pretty=%B")
    message = result.stdout.strip() if result.returncode == 0 else ""
    return message or "Release"


def create_tag(tag: str) -> bool:
    result = run_git("tag", "-a", tag, "-m", latest_commit_message())
    if result.returncode != 0:
        print(f"✗ 创建标签失败: {result.stderr.strip() or '未知错误'}")
        return False
    print(f"✓ 成功创建标签: {tag}")
    return True


def push_tag(tag: str) -> bool:
    result = run_git("push", "origin", tag)
    if result.returncode != 0:
        print(f"✗ 推送标签失败: {result.stderr.strip() or '未知错误'}")
        return False
    print(f"✓ 成功推送标签到远程: {tag}")
    return True


def run(dry_run: bool) -> bool:
    tag = next_tag()
    print(f"\n📦 新版本: {tag}\n")
    if dry_run:
        print("🔍 演习模式：以下是将要执行的操作")
        print(f"  1. 创建标签: {tag}")
        print(f"  2. 推送到远程: git push origin {tag}")
        return True

    if not check_git_status():
        return False
    if input(f"即将创建并推送标签: {tag}\n确认继续？(Y/n): ").strip().lower() == "n":
        print("✗ 操作已取消")
        return False

    for args in (("pull", "--rebase"), ("push",)):
        result = run_git(*args)
        if result.returncode != 0:
            print(f"✗ git {' '.join(args)} 失败: {result.stderr.strip() or '未知错误'}")
            return False
    print("✓ 已同步并推送最新 commit")

    if not create_tag(tag):
        return False
    if not push_tag(tag):
        print("⚠ 标签已创建但推送失败，可手动执行：")
        print(f"   git push origin {tag}")
        return False

    print(f"\n✓ 发布成功！新版本: {tag}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--dry-run", action="store_true", help="仅显示将要创建的版本号，不实际操作")
    args = parser.parse_args()
    return 0 if run(dry_run=args.dry_run) else 1


if __name__ == "__main__":
    sys.exit(main())
