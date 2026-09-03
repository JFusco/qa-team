#!/usr/bin/env bash

set -euo pipefail

SKILL_NAME="qa-team"

usage() {
  cat <<'EOF'
Usage: ./setup.sh [--ide codex|claude|both]

Install qa-team as a global skill for Codex, Claude, or both.

Options:
  --ide VALUE   Install for codex, claude, or both.
  -h, --help    Show this help text.

With no arguments, setup.sh prompts for the target IDE.
EOF
}

fail_usage() {
  printf 'Error: %s\n\n' "$1" >&2
  usage >&2
  exit 2
}

selected_ide=""
while (($# > 0)); do
  case "$1" in
    --ide)
      (($# >= 2)) || fail_usage "--ide requires a value"
      [[ -z "$selected_ide" ]] || fail_usage "--ide may be supplied only once"
      selected_ide="$2"
      shift 2
      ;;
    --ide=*)
      [[ -z "$selected_ide" ]] || fail_usage "--ide may be supplied only once"
      selected_ide="${1#--ide=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      fail_usage "unknown argument: $1"
      ;;
  esac
done

if [[ -z "$selected_ide" ]]; then
  printf '%s\n' \
    'Install qa-team for:' \
    '  1) Codex' \
    '  2) Claude' \
    '  3) Both'
  printf 'Choose 1, 2, or 3: '
  IFS= read -r choice || fail_usage "no IDE selection was provided"
  case "$choice" in
    1) selected_ide="codex" ;;
    2) selected_ide="claude" ;;
    3) selected_ide="both" ;;
    *) fail_usage "selection must be 1, 2, or 3" ;;
  esac
fi

case "$selected_ide" in
  codex|claude|both) ;;
  *) fail_usage "--ide must be codex, claude, or both" ;;
esac

if [[ -z "${HOME:-}" ]]; then
  printf 'Error: HOME must be set.\n' >&2
  exit 1
fi

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
codex_root="${CODEX_HOME:-$HOME/.codex}"

destinations=()
labels=()
case "$selected_ide" in
  codex)
    destinations+=("$codex_root/skills/$SKILL_NAME")
    labels+=("Codex")
    ;;
  claude)
    destinations+=("$HOME/.claude/skills/$SKILL_NAME")
    labels+=("Claude")
    ;;
  both)
    destinations+=("$codex_root/skills/$SKILL_NAME" "$HOME/.claude/skills/$SKILL_NAME")
    labels+=("Codex" "Claude")
    ;;
esac

resolve_directory() {
  CDPATH= cd -- "$1" 2>/dev/null && pwd -P
}

preflight_destination() {
  local destination="$1"
  local label="$2"
  local parent=""
  local probe=""
  local next_probe=""
  local resolved=""

  if [[ -L "$destination" ]]; then
    resolved="$(resolve_directory "$destination" || true)"
    if [[ -n "$resolved" && "$resolved" == "$script_dir" ]]; then
      return 0
    fi
    printf 'Error: %s destination is a broken symlink or points elsewhere: %s\n' "$label" "$destination" >&2
    return 1
  fi

  if [[ -e "$destination" ]]; then
    printf 'Error: %s destination already exists and will not be replaced: %s\n' "$label" "$destination" >&2
    return 1
  fi

  parent="$(dirname -- "$destination")"
  probe="$parent"
  while [[ ! -e "$probe" && ! -L "$probe" ]]; do
    next_probe="$(dirname -- "$probe")"
    [[ "$next_probe" != "$probe" ]] || break
    probe="$next_probe"
  done
  if [[ ! -d "$probe" ]]; then
    printf 'Error: %s destination has a non-directory parent and cannot be installed: %s\n' "$label" "$probe" >&2
    return 1
  fi

  return 0
}

# Check every selected target before creating any directory or link.
for index in "${!destinations[@]}"; do
  preflight_destination "${destinations[$index]}" "${labels[$index]}" || exit 1
done

for index in "${!destinations[@]}"; do
  destination="${destinations[$index]}"
  label="${labels[$index]}"

  # The Codex and Claude skills directories may resolve to the same shared
  # directory. Recheck after each install so selecting both remains idempotent.
  if [[ -L "$destination" ]]; then
    printf '%s already installed: %s -> %s\n' "$label" "$destination" "$script_dir"
    continue
  fi

  mkdir -p -- "$(dirname -- "$destination")"
  ln -s -- "$script_dir" "$destination"
  printf '%s installed: %s -> %s\n' "$label" "$destination" "$script_dir"
done

if [[ "$selected_ide" == "both" ]]; then
  printf 'Reload the selected IDEs so they can discover the skill.\n'
else
  printf 'Reload the selected IDE so it can discover the skill.\n'
fi
