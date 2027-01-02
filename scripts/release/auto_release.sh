#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=false
for arg in "$@"; do
    case "$arg" in
        -d|--dry-run|--DryRun)
            DRY_RUN=true
            ;;
        *)
            echo "未知参数: $arg" >&2
            echo "用法: $0 [--dry-run]" >&2
            exit 1
            ;;
    esac
done

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo"

args=(run --locked python scripts/release/auto_release.py)
[[ "$DRY_RUN" == true ]] && args+=(--dry-run)
exec uv "${args[@]}"
