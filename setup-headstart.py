#!/usr/bin/env python3
"""HeadStart setup demo.

Detects this computer, clones main when this file is not already inside
a checkout, then fast-forwards main on later runs. It registers the
native host. On Mac and Linux it asks which browser to use and opens
that browser's extensions page. On Windows it prints the folder and
leaves the browser closed.

Chrome still needs one click: Developer mode, then Load unpacked, on the
folder this script prints.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/kkgarai/HeadStart.git"
BRANCH = "main"


def home() -> Path:
    return Path.home()


def clone_dest() -> Path:
    return home() / "HeadStart"


def repo_root_from(path: Path) -> Path | None:
    if (path / "manifest.json").is_file() and (path / "extension").is_dir():
        return path
    return None


def this_checkout() -> Path | None:
    here = Path(__file__).resolve().parent
    return repo_root_from(here) or repo_root_from(here.parent)


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=False, **kwargs)


def ensure_tools() -> None:
    missing = [name for name in ("git", "python3" if os.name != "nt" else "") if name and shutil.which(name) is None]
    if os.name == "nt":
        if not (shutil.which("py") or shutil.which("python") or shutil.which("python3")):
            missing.append("Python 3")
    if missing:
        raise SystemExit("Required and not found: " + ", ".join(missing))


def canon_repo(url: str) -> str:
    text = (url or "").strip().rstrip("/")
    if text.endswith(".git"):
        text = text[:-4]
    return text


def point_origin(dest: Path) -> None:
    result = run(["git", "-C", str(dest), "remote", "get-url", "origin"], capture_output=True, text=True)
    url = (result.stdout or "").strip()
    if "kkgarai/HeadStart" not in url or canon_repo(url) == canon_repo(REPO):
        return
    if run(["git", "-C", str(dest), "remote", "set-url", "origin", REPO]).returncode != 0:
        raise SystemExit("Could not set the repository address.")


def branch_name(dest: Path) -> str:
    """The branch this clone is already on. Keep that branch on later runs."""
    result = run(
        ["git", "-C", str(dest), "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
    )
    name = (result.stdout or "").strip()
    if name and name != "HEAD":
        return name
    return "main"


def track_branch(dest: Path, branch: str) -> None:
    """A --single-branch clone only fetches its first branch. Add this one."""
    result = run(
        ["git", "-C", str(dest), "config", "--get-all", "remote.origin.fetch"],
        capture_output=True,
        text=True,
    )
    needle = f"refs/heads/{branch}:"
    if any(needle in line for line in (result.stdout or "").splitlines()):
        return
    if run(["git", "-C", str(dest), "remote", "set-branches", "--add", "origin", branch]).returncode != 0:
        raise SystemExit("Could not track " + branch + ".")


def update_checkout(dest: Path) -> None:
    point_origin(dest)
    branch = BRANCH
    print(f"Updating {dest} ({branch})")
    track_branch(dest, branch)
    if run(["git", "-C", str(dest), "fetch", "origin", branch]).returncode != 0:
        raise SystemExit("Could not fetch.")
    if run(["git", "-C", str(dest), "checkout", "-B", branch, f"origin/{branch}"]).returncode != 0:
        raise SystemExit("Could not switch to " + branch + ".")
    if run(["git", "-C", str(dest), "pull", "--ff-only", "origin", branch]).returncode != 0:
        raise SystemExit("Could not fast-forward " + branch + ".")


LAUNCHERS = (
    "Setup Mac.command",
    "Setup Windows.bat",
    "Setup Linux.sh",
    "Install Mac.command",
    "Install Windows.bat",
    "Install Linux.sh",
    "Uninstall Mac.command",
    "Uninstall Windows.bat",
    "Uninstall Linux.sh",
    "setup-headstart.py",
)


def place_launchers(root: Path) -> None:
    """Copy the downloaded installers and uninstallers into this checkout."""
    raw = os.environ.get("HEADSTART_LAUNCHER_DIR", "").strip()
    if not raw:
        return
    src = Path(raw).expanduser().resolve()
    dest = (root / "setup").resolve()
    if not src.is_dir():
        raise SystemExit(f"Installer folder is missing: {src}")
    if src == dest:
        return
    dest.mkdir(parents=True, exist_ok=True)
    found = False
    for name in LAUNCHERS:
        file = src / name
        if not file.is_file():
            continue
        found = True
        target = dest / name
        if file.resolve() == target:
            continue
        shutil.copy2(file, target)
        if os.name != "nt" and name.endswith((".command", ".sh")):
            target.chmod(target.stat().st_mode | 0o111)
    if not found:
        raise SystemExit("The downloaded folder has no installers.")
    print(f"Copied installers into {dest}")


def launcher_download_dir(root: Path) -> Path | None:
    """The unzipped Netlify folder, when removing it will not touch anything else."""
    raw = os.environ.get("HEADSTART_LAUNCHER_DIR", "").strip()
    if not raw:
        return None
    src = Path(raw).expanduser().resolve()
    dest = (root / "setup").resolve()
    if not src.is_dir() or src == dest:
        return None
    home_dir = home().resolve()
    clone = root.resolve()
    if src in {home_dir, clone, dest}:
        return None
    if src.parent == home_dir and src.name in {"Downloads", "Desktop", "Documents"}:
        return None
    try:
        clone.relative_to(src)
    except ValueError:
        pass
    else:
        return None
    allowed_files = set(LAUNCHERS) | {".DS_Store", "Thumbs.db", "desktop.ini"}
    for child in src.iterdir():
        if child.name == "__MACOSX" and child.is_dir():
            continue
        if child.is_file() and child.name in allowed_files:
            continue
        print(f"Left the unzipped folder in place because it contains other files: {src}")
        return None
    if not any((dest / name).is_file() for name in LAUNCHERS):
        return None
    return src


def _schedule_windows_remove(src: Path) -> None:
    """The installer window still has this folder open. Remove it after that window closes."""
    flags = 0x08000000
    command = (
        "for /L %i in (1,1,30) do @("
        f'rmdir /s /q "{src}" >nul 2>&1 && exit /b 0'
        " & timeout /t 1 /nobreak >nul)"
    )
    subprocess.Popen(
        ["cmd", "/c", command],
        cwd=str(home()),
        creationflags=flags,
        close_fds=True,
    )


def retire_download(root: Path) -> None:
    """Remove the unzipped Netlify folder after its files are in setup/."""
    src = launcher_download_dir(root)
    if src is None:
        return
    if os.name == "nt":
        _schedule_windows_remove(src)
        print("The unzipped download folder is removed when this window closes.")
        return
    os.chdir(home())
    shutil.rmtree(src)
    print(f"Removed the unzipped download folder: {src}")


def ensure_checkout() -> Path:
    here = this_checkout()
    if here is not None:
        ensure_tools()
        if os.environ.get("HEADSTART_SETUP_UPDATED") != "1":
            update_checkout(here)
            place_launchers(here)
            os.environ["HEADSTART_SETUP_UPDATED"] = "1"
            script = here / "setup" / "setup-headstart.py"
            if not script.is_file():
                script = here / "setup-headstart.py"
            if script.is_file():
                os.execv(sys.executable, [sys.executable, str(script), *sys.argv[1:]])
        place_launchers(here)
        return here
    ensure_tools()
    dest = clone_dest()
    if dest.exists() and not (dest / ".git").is_dir():
        raise SystemExit(f"{dest} exists and is not a git checkout.")
    if not (dest / ".git").is_dir():
        print(f"Cloning {BRANCH} into {dest}")
        result = run(["git", "clone", "--branch", BRANCH, "--single-branch", REPO, str(dest)])
        if result.returncode != 0:
            raise SystemExit("Clone failed.")
    else:
        update_checkout(dest)
    place_launchers(dest)
    script = dest / "setup" / "setup-headstart.py"
    if not script.is_file():
        script = dest / "setup-headstart.py"
    if not script.is_file():
        raise SystemExit("Checkout has no setup/setup-headstart.py.")
    result = subprocess.run([sys.executable, str(script), *sys.argv[1:]])
    retire_download(dest)
    raise SystemExit(result.returncode)


class Browser:
    def __init__(self, label: str, url: str, launch: list[str]):
        self.label = label
        self.url = url
        self.launch = launch


def _mac_app(names: list[str]) -> Path | None:
    roots = [Path("/Applications"), home() / "Applications"]
    for root in roots:
        for name in names:
            app = root / name
            if app.is_dir():
                return app
    return None


def _win_exe(names: list[str]) -> Path | None:
    roots = []
    for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        raw = os.environ.get(key)
        if raw:
            roots.append(Path(raw))
    for root in roots:
        for name in names:
            exe = root / name
            if exe.is_file():
                return exe
    return None


def _linux_bin(names: list[str]) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def installed_browsers() -> list[Browser]:
    """Chromium browsers that can be launched. Leftover profile folders are ignored."""
    catalog = [
        ("Google Chrome", "chrome://extensions", ["Google Chrome.app"], [r"Google\Chrome\Application\chrome.exe"], ["google-chrome", "google-chrome-stable"]),
        ("Chrome Beta", "chrome://extensions", ["Google Chrome Beta.app"], [r"Google\Chrome Beta\Application\chrome.exe"], ["google-chrome-beta"]),
        ("Chrome Dev", "chrome://extensions", ["Google Chrome Dev.app"], [r"Google\Chrome Dev\Application\chrome.exe"], ["google-chrome-unstable"]),
        ("Chrome Canary", "chrome://extensions", ["Google Chrome Canary.app"], [r"Google\Chrome SxS\Application\chrome.exe"], []),
        ("Microsoft Edge", "edge://extensions", ["Microsoft Edge.app"], [r"Microsoft\Edge\Application\msedge.exe"], ["microsoft-edge", "microsoft-edge-stable"]),
        ("Brave", "brave://extensions", ["Brave Browser.app"], [r"BraveSoftware\Brave-Browser\Application\brave.exe"], ["brave-browser", "brave"]),
        ("Vivaldi", "vivaldi://extensions", ["Vivaldi.app"], [r"Vivaldi\Application\vivaldi.exe"], ["vivaldi", "vivaldi-stable"]),
        ("Chromium", "chrome://extensions", ["Chromium.app"], [r"Chromium\Application\chrome.exe"], ["chromium", "chromium-browser"]),
    ]
    found: list[Browser] = []
    for label, url, mac_apps, win_exes, linux_bins in catalog:
        launch: list[str] = []
        if sys.platform == "darwin":
            app = _mac_app(mac_apps)
            if app is None:
                continue
            launch = ["open", "-a", str(app), url]
        elif os.name == "nt":
            exe = _win_exe(win_exes)
            if exe is None:
                continue
            launch = [str(exe), url]
        else:
            binary = _linux_bin(linux_bins)
            if binary is None:
                continue
            launch = [binary, url]
        found.append(Browser(label, url, launch))
    return found


def choose_browser(found: list[Browser]) -> Browser | None:
    if not found:
        return None
    if len(found) == 1 or not sys.stdin.isatty():
        print("Browser: " + found[0].label)
        return found[0]
    print("Choose a browser:")
    for index, browser in enumerate(found, 1):
        print(f"  {index}. {browser.label}")
    while True:
        raw = input("Number [1]: ").strip()
        if raw == "":
            return found[0]
        if raw.isdigit() and 1 <= int(raw) <= len(found):
            return found[int(raw) - 1]
        print("Enter a number from the list.")


def register_host(root: Path) -> int:
    script = root / "extension" / "skill" / "scripts" / "install-native-host.py"
    if not script.is_file():
        print(f"Missing {script}", file=sys.stderr)
        return 1
    print("Registering the local planner host…")
    return run([sys.executable, str(script)], cwd=str(root)).returncode


def open_extensions(browser: Browser | None) -> None:
    if browser is None or not browser.launch:
        print("No Chromium browser was launched. Open its extensions page yourself.")
        return
    print(f"Opening {browser.label} at {browser.url}")
    run(browser.launch)


def main() -> int:
    if "--list-browsers" in sys.argv:
        for browser in installed_browsers():
            print(browser.label)
        return 0
    root = ensure_checkout()
    print(f"HeadStart folder: {root}")
    retire_download(root)
    if os.name == "nt":
        status = register_host(root)
        print()
        print("Open chrome://extensions in the browser.")
        print("  Developer mode → Load unpacked →")
        print(f"  {root}")
        print("Then click the HeadStart toolbar icon.")
        return status
    browser = choose_browser(installed_browsers())
    if browser is None:
        print("No Chrome, Edge, Brave, Vivaldi, or Chromium install was found.")
    status = register_host(root)
    open_extensions(browser)
    print()
    print("One step is still in the browser:")
    print("  Developer mode → Load unpacked →")
    print(f"  {root}")
    print("Then click the HeadStart toolbar icon.")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
