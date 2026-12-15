#!/bin/bash
cd "$(dirname "$0")" || exit 1
here="$PWD"
root=""
py=""
if [ -f "$here/manifest.json" ] && [ -f "$here/setup-headstart.py" ]; then
  root="$here"
  py="$here/setup-headstart.py"
elif [ -f "$here/../manifest.json" ] && [ -f "$here/setup-headstart.py" ]; then
  root="$(cd "$here/.." && pwd)"
  py="$here/setup-headstart.py"
fi
if [ -n "$root" ]; then
  python3 "$py"
  status=$?
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 is required."
    status=1
  elif ! command -v git >/dev/null 2>&1; then
    echo "Git is required."
    status=1
  else
    branch="main"
    repo="https://github.com/kkgarai/HeadStart.git"
    dest="$HOME/HeadStart"
    if [ ! -d "$dest/.git" ]; then
      git clone --branch "$branch" --single-branch "$repo" "$dest" || status=$?
    else
      url=$(git -C "$dest" remote get-url origin 2>/dev/null || true)
      case "$url" in
        *kkgarai/HeadStart*) git -C "$dest" remote set-url origin "$repo" || status=$? ;;
      esac
      if [ -z "${status:-}" ]; then
        if ! git -C "$dest" config --get-all remote.origin.fetch | grep -q "refs/heads/${branch}:"; then
          git -C "$dest" remote set-branches --add origin "$branch" || status=$?
        fi
      fi
      if [ -z "${status:-}" ]; then
        git -C "$dest" fetch origin "$branch" || status=$?
      fi
      if [ -z "${status:-}" ]; then
        git -C "$dest" checkout -B "$branch" "origin/$branch" || status=$?
      fi
      if [ -z "${status:-}" ]; then
        git -C "$dest" pull --ff-only origin "$branch" || status=$?
      fi
    fi
    if [ -z "${status:-}" ]; then
      export HEADSTART_LAUNCHER_DIR="$here"
      python3 "$here/setup-headstart.py"
      status=$?
    fi
  fi
fi
echo
if [ "$status" -eq 0 ]; then
  echo "Install finished. Load unpacked the folder printed above, then click the toolbar icon."
else
  echo "Install did not finish. Read the message above."
fi
echo
read -r -p "Press Return to close..."
exit "$status"
