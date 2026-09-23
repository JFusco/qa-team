#!/usr/bin/env bash

set -euo pipefail

SKILL_NAME="qa-team"

usage() {
  cat <<'EOF'
Usage: bash setup.sh [codex] [claude] [options]

Install qa-team and its required companion skills for supported hosts.

Hosts:
  codex                         Install for Codex.
  claude                        Install for Claude.

Options:
  --codex-home=<absolute-path>  Override CODEX_HOME or $HOME/.codex.
  --claude-home=<absolute-path> Override $HOME/.claude.
  -h, --help                    Show this help text.

Name both hosts to install both. With no host names, explicit home options
select their matching hosts; with no arguments, existing configured roots are
auto-detected. Home options require the equals form shown above.
EOF
}

fail() {
  printf 'Error: %s\n' "$1" >&2
  exit 1
}

fail_usage() {
  printf 'Error: %s\n\n' "$1" >&2
  usage >&2
  exit 2
}

require_absolute_cli_path() {
  local option="$1"
  local value="$2"

  [[ -n "$value" ]] || fail_usage "$option requires a non-empty absolute path"
  [[ "$value" == /* ]] || fail_usage "$option must be an absolute path: $value"
}

requested_hosts=()
codex_requested=0
claude_requested=0
codex_home_option=""
claude_home_option=""
codex_home_seen=0
claude_home_seen=0
help_requested=0

# Parse and validate the complete command line before inspecting or changing any
# destination. Host names are positional; path-valued options use = exclusively.
for argument in "$@"; do
  case "$argument" in
    codex)
      [[ "$codex_requested" -eq 0 ]] || fail_usage "host 'codex' may be supplied only once"
      codex_requested=1
      requested_hosts+=("codex")
      ;;
    claude)
      [[ "$claude_requested" -eq 0 ]] || fail_usage "host 'claude' may be supplied only once"
      claude_requested=1
      requested_hosts+=("claude")
      ;;
    --codex-home=*)
      [[ "$codex_home_seen" -eq 0 ]] || fail_usage "--codex-home may be supplied only once"
      codex_home_seen=1
      codex_home_option="${argument#*=}"
      require_absolute_cli_path "--codex-home" "$codex_home_option"
      ;;
    --claude-home=*)
      [[ "$claude_home_seen" -eq 0 ]] || fail_usage "--claude-home may be supplied only once"
      claude_home_seen=1
      claude_home_option="${argument#*=}"
      require_absolute_cli_path "--claude-home" "$claude_home_option"
      ;;
    --codex-home|--claude-home)
      fail_usage "$argument requires the equals form: $argument=<absolute-path>"
      ;;
    --ide|--ide=*)
      fail_usage "--ide is not supported; name codex and/or claude as positional hosts"
      ;;
    -h|--help)
      [[ "$help_requested" -eq 0 ]] || fail_usage "--help may be supplied only once"
      help_requested=1
      ;;
    -*)
      fail_usage "unknown option: $argument"
      ;;
    *)
      fail_usage "unknown host '$argument' (expected: codex or claude)"
      ;;
  esac
done

if [[ "$help_requested" -eq 1 ]]; then
  if [[ "${#requested_hosts[@]}" -ne 0 || "$codex_home_seen" -eq 1 || "$claude_home_seen" -eq 1 ]]; then
    fail_usage "--help cannot be combined with hosts or home options"
  fi
  usage
  exit 0
fi

explicit_host_count="${#requested_hosts[@]}"
if [[ "$explicit_host_count" -gt 0 ]]; then
  if [[ "$codex_home_seen" -eq 1 && "$codex_requested" -eq 0 ]]; then
    fail_usage "--codex-home is unused unless codex is selected"
  fi
  if [[ "$claude_home_seen" -eq 1 && "$claude_requested" -eq 0 ]]; then
    fail_usage "--claude-home is unused unless claude is selected"
  fi
elif [[ "$codex_home_seen" -eq 1 || "$claude_home_seen" -eq 1 ]]; then
  [[ "$codex_home_seen" -eq 0 ]] || requested_hosts+=("codex")
  [[ "$claude_home_seen" -eq 0 ]] || requested_hosts+=("claude")
fi

home_value="${HOME:-}"
codex_root=""
claude_root=""

if [[ "$codex_home_seen" -eq 1 ]]; then
  codex_root="$codex_home_option"
elif [[ -n "${CODEX_HOME:-}" ]]; then
  codex_root="$CODEX_HOME"
elif [[ -n "$home_value" ]]; then
  codex_root="$home_value/.codex"
fi

if [[ "$claude_home_seen" -eq 1 ]]; then
  claude_root="$claude_home_option"
elif [[ -n "$home_value" ]]; then
  claude_root="$home_value/.claude"
fi

validate_resolved_root() {
  local host="$1"
  local value="$2"
  local source="$3"

  [[ -n "$value" ]] || fail "$host has no install root; set HOME or pass --$host-home=<absolute-path>"
  [[ "$value" == /* ]] || fail "$source must resolve to an absolute path for $host: $value"
}

# With no positional hosts or home options, mirror ai-orchestration's behavior:
# select only hosts whose configured global roots already exist.
if [[ "${#requested_hosts[@]}" -eq 0 ]]; then
  if [[ -n "$codex_root" ]]; then
    validate_resolved_root "codex" "$codex_root" "CODEX_HOME or HOME"
    [[ ! -d "$codex_root" ]] || requested_hosts+=("codex")
  fi
  if [[ -n "$claude_root" ]]; then
    validate_resolved_root "claude" "$claude_root" "HOME"
    [[ ! -d "$claude_root" ]] || requested_hosts+=("claude")
  fi
  if [[ "${#requested_hosts[@]}" -eq 0 ]]; then
    fail_usage "no configured Codex or Claude root was found; name at least one host"
  fi
fi

for host in "${requested_hosts[@]}"; do
  case "$host" in
    codex)
      if [[ "$codex_home_seen" -eq 1 ]]; then
        validate_resolved_root "codex" "$codex_root" "--codex-home"
      elif [[ -n "${CODEX_HOME:-}" ]]; then
        validate_resolved_root "codex" "$codex_root" "CODEX_HOME"
      else
        validate_resolved_root "codex" "$codex_root" "HOME"
      fi
      ;;
    claude)
      if [[ "$claude_home_seen" -eq 1 ]]; then
        validate_resolved_root "claude" "$claude_root" "--claude-home"
      else
        validate_resolved_root "claude" "$claude_root" "HOME"
      fi
      ;;
  esac
done

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"

required_directories=(
  "agents"
  "references"
  "scripts"
  "scripts/qa_harness_lib"
  "scripts/qa_harness_lib/cli"
  "scripts/qa_harness_lib/cms"
  "scripts/qa_harness_lib/execution"
  "scripts/qa_harness_lib/memory"
  "scripts/qa_harness_lib/orchestration"
  "scripts/qa_harness_lib/planning"
  "scripts/qa_harness_lib/remediation"
  "scripts/qa_harness_lib/tickets"
)
required_files=(
  "SKILL.md"
  "agents/openai.yaml"
  "references/azure-repos.md"
  "references/browser-execution.md"
  "references/cms-authoring.md"
  "references/findings-and-ticketing.md"
  "references/github-issues.md"
  "references/github-pull-requests.md"
  "references/harness-contract.md"
  "references/playwright-capture.md"
  "references/regression-strategy.md"
  "references/remediation.md"
  "references/role-briefs.md"
  "references/ux-accessibility.md"
  "companion-skills.json"
  "scripts/toolchain_doctor.mjs"
  "references/companion-skills.md"
  "package.json"
  "pnpm-lock.yaml"
  "scripts/playwright_capture.mjs"
  "scripts/qa_harness.py"
  "scripts/qa_harness_lib/__init__.py"
  "scripts/qa_harness_lib/constants.py"
  "scripts/qa_harness_lib/core.py"
  "scripts/qa_harness_lib/handoff.py"
  "scripts/qa_harness_lib/cli/__init__.py"
  "scripts/qa_harness_lib/cms/__init__.py"
  "scripts/qa_harness_lib/cms/catalog.json"
  "scripts/qa_harness_lib/execution/__init__.py"
  "scripts/qa_harness_lib/memory/__init__.py"
  "scripts/qa_harness_lib/planning/__init__.py"
  "scripts/qa_harness_lib/remediation/__init__.py"
  "scripts/qa_harness_lib/tickets/__init__.py"
)

for relative_path in "${required_directories[@]}"; do
  [[ -d "$script_dir/$relative_path" ]] || fail "qa-team checkout is incomplete; missing directory: $script_dir/$relative_path"
  [[ -r "$script_dir/$relative_path" && -x "$script_dir/$relative_path" ]] || fail "qa-team checkout is unusable; directory is not readable and searchable: $script_dir/$relative_path"
done
for relative_path in "${required_files[@]}"; do
  [[ -f "$script_dir/$relative_path" ]] || fail "qa-team checkout is incomplete; missing file: $script_dir/$relative_path"
  [[ -r "$script_dir/$relative_path" ]] || fail "qa-team checkout is unusable; file is not readable: $script_dir/$relative_path"
done

command -v python3 >/dev/null 2>&1 || fail "Python 3.13 or newer is required to run the qa-team harness; install python3 and retry"
if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 13) else 1)'; then
  python_version="$(python3 --version 2>&1 || true)"
  fail "Python 3.13 or newer is required to run the qa-team harness (found: ${python_version:-unknown version})"
fi
if ! python3 -B "$script_dir/scripts/qa_harness.py" --help >/dev/null; then
  fail "qa-team harness preflight failed; restore the checkout or fix the reported Python error, then retry"
fi
command -v node >/dev/null 2>&1 || fail "Node.js 24.14.0 or newer is required for Playwright evidence capture; install node and retry"
if ! node -e 'const [major, minor] = process.versions.node.split(".").map(Number); process.exit(major > 24 || (major === 24 && minor >= 14) ? 0 : 1)'; then
  node_version="$(node --version 2>&1 || true)"
  fail "Node.js 24.14.0 or newer is required for Playwright evidence capture (found: ${node_version:-unknown version})"
fi
command -v pnpm >/dev/null 2>&1 || fail "pnpm 10.33.0 is required to install the pinned Playwright adapter; enable Corepack and retry"

destinations=()
labels=()
sources=()
companion_names=()
while IFS= read -r companion; do
  [[ -f "$script_dir/skills/$companion/SKILL.md" ]] || fail "missing companion skill: $companion"
  companion_names+=("$companion")
done < <(python3 -c 'import json,sys; print("\n".join(item["name"] for item in json.load(open(sys.argv[1]))["skills"]))' "$script_dir/companion-skills.json")
[[ "${#companion_names[@]}" -eq 6 ]] || fail "companion manifest must contain all six skills"
for host in "${requested_hosts[@]}"; do
  case "$host" in
    codex)
      destinations+=("$codex_root/skills/$SKILL_NAME")
      labels+=("Codex")
      selected_root="$codex_root"
      ;;
    claude)
      destinations+=("$claude_root/skills/$SKILL_NAME")
      labels+=("Claude")
      selected_root="$claude_root"
      ;;
  esac
  sources+=("$script_dir")
  for companion in "${companion_names[@]}"; do
    destinations+=("$selected_root/skills/$companion")
    labels+=("$host $companion")
    sources+=("$script_dir/skills/$companion")
  done
done

resolve_directory() {
  CDPATH= cd -- "$1" 2>/dev/null && pwd -P
}

preflight_destination() {
  local destination="$1"
  local label="$2"
  local source="$3"
  local parent=""
  local probe=""
  local next_probe=""
  local resolved=""

  if [[ -L "$destination" ]]; then
    resolved="$(resolve_directory "$destination" || true)"
    if [[ -n "$resolved" && "$resolved" == "$source" ]]; then
      return 0
    fi
    printf 'Error: %s destination is a broken symlink or points elsewhere: %s\n' "$label" "$destination" >&2
    printf 'Move that link aside, or select a different absolute home path, then retry.\n' >&2
    return 1
  fi

  if [[ -e "$destination" ]]; then
    printf 'Error: %s destination exists and is not the qa-team link: %s\n' "$label" "$destination" >&2
    printf 'Move that file or directory aside, or select a different absolute home path, then retry.\n' >&2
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
    printf 'Error: %s destination has a non-directory ancestor: %s\n' "$label" "$probe" >&2
    printf 'Move the conflicting path aside or select a different absolute home path, then retry.\n' >&2
    return 1
  fi
  if [[ ! -w "$probe" || ! -x "$probe" ]]; then
    printf 'Error: %s destination cannot be created below non-writable ancestor: %s\n' "$label" "$probe" >&2
    printf 'Fix that directory permission or select a writable absolute home path, then retry.\n' >&2
    return 1
  fi

  return 0
}

# Check every selected target before creating any directory or link.
for index in "${!destinations[@]}"; do
  preflight_destination "${destinations[$index]}" "${labels[$index]}" "${sources[$index]}" || exit 1
done

printf 'Installing pinned companion runtimes and hermetic Chromium...\n'
pnpm --dir "$script_dir" install --frozen-lockfile || fail "pnpm install failed; fix dependency access and retry"
PLAYWRIGHT_BROWSERS_PATH=0 pnpm --dir "$script_dir" exec playwright install chromium \
  || fail "Playwright Chromium installation failed; fix browser download access and retry"
node "$script_dir/scripts/playwright_capture.mjs" doctor --json >/dev/null \
  || fail "Playwright capture preflight failed; reinstall the pinned Chromium build and retry"

node "$script_dir/scripts/toolchain_doctor.mjs" --json > /dev/null \
  || fail "Companion toolchain preflight failed; run node scripts/toolchain_doctor.mjs --json for details"

created_links=()
created_sources=()
rollback_created_links() {
  local status="$?"
  local index=""
  local created=""
  local resolved=""

  trap - EXIT
  if [[ "$status" -ne 0 && "${#created_links[@]}" -gt 0 ]]; then
    printf 'Install failed; rolling back links created by this run.\n' >&2
    for ((index=${#created_links[@]} - 1; index >= 0; index--)); do
      created="${created_links[$index]}"
      resolved="$(resolve_directory "$created" || true)"
      if [[ -L "$created" && -n "$resolved" && "$resolved" == "${created_sources[$index]}" ]]; then
        if rm -- "$created"; then
          printf 'Rolled back: %s\n' "$created" >&2
        else
          printf 'Warning: could not roll back link: %s\n' "$created" >&2
        fi
      fi
    done
  fi
  exit "$status"
}
trap rollback_created_links EXIT

for index in "${!destinations[@]}"; do
  destination="${destinations[$index]}"
  label="${labels[$index]}"
  source="${sources[$index]}"

  # Two configured roots may resolve to the same directory. Recheck after each
  # link so that selecting both remains idempotent in that layout.
  if [[ -L "$destination" ]]; then
    resolved="$(resolve_directory "$destination" || true)"
    if [[ -n "$resolved" && "$resolved" == "$source" ]]; then
      printf '%s already installed: %s -> %s\n' "$label" "$destination" "$source"
      continue
    fi
    fail "$label destination changed after preflight and was not modified: $destination"
  fi

  mkdir -p -- "$(dirname -- "$destination")"
  ln -s -- "$source" "$destination"
  created_links+=("$destination")
  created_sources+=("$source")
  printf '%s installed: %s -> %s\n' "$label" "$destination" "$source"
done

if [[ "${#requested_hosts[@]}" -gt 1 ]]; then
  printf 'Done. Reload the selected hosts so they can discover qa-team.\n'
else
  printf 'Done. Reload the selected host so it can discover qa-team.\n'
fi
