# HeadStart

Chrome extension for an engineer’s shift. Version **1.6.0**.

## Install

Git and Python 3 must already be on this computer. This package does not install them. It also does not install Claude Code, or the OrgCS, Slack, Gmail, or Calendar logins.

1. Download the zip. Do not clone the repository. Do not download one installer file on its own.

The installer and uninstaller files are not in this repository. They are only in that download, and the installer copies them into `setup/` after it fetches the extension.

[![Download](https://img.shields.io/badge/Download-HeadStart-2ea44f?style=for-the-badge)](https://headstart-kkg.netlify.app/)

2. Unzip it. The first time, double-click `Setup`, not `Install`.

| This computer | First time | Later, if the helper is missing |
|---|---|---|
| Mac | `Setup Mac.command` | `Install Mac.command` |
| Windows | `Setup Windows.bat` | `Install Windows.bat` |
| Linux | `Setup Linux.sh` | `Install Linux.sh` |

`Setup` downloads HeadStart and opens the extensions page. `Install` does not download anything. Use it only when the HeadStart folder is already there and the toolbar cannot start the helper.

4. If the installer does not open the first time:

   **macOS**

   The message says `Setup Mac.command` was not opened. Click **Done**. Do not move the file to the Bin.

   - Open **System Settings**.
   - Click **Privacy & Security**.
   - Scroll down and click **Open Anyway**.
   - Click **Open**.

   **Open Anyway** is under Security:

   <img src="docs/open-anyway.png" alt="Open Anyway under Privacy and Security" width="420">

   **Windows**

   If SmartScreen appears, allow `Setup Windows.bat` once.

   **Linux**

   Run `chmod +x "Setup Linux.sh"`, then double-click it again.

5. If the installer asks which browser, pick one. It downloads HeadStart to `~/HeadStart` on Mac and Linux, and to `%USERPROFILE%\HeadStart` on Windows, copies the installers and uninstallers into that folder’s `setup` directory, then opens that browser’s extensions page.

6. In that browser, turn on **Developer mode**, click **Load unpacked**, and choose the folder it printed.

7. Click the HeadStart toolbar icon.

## First run

Open HeadStart.

1. For the Express token, click **Use DevBar**, or let it fill in if it is already on this computer.
2. Pick the model and the runner.
3. Sign in to OrgCS, GUS, Slack, Gmail, and Calendar only if AI Suite has not already done that.
4. Click **Run Planner**.

The same steps are on the [HeadStart canvas](https://salesforce.enterprise.slack.com/docs/T01G0063H29/F0C3D408Y4V).

If the bridge has stopped, double-click the installer again. In the HeadStart folder it is inside `setup/`.

## Uninstall the host

Double-click the uninstaller in that same folder. Then open `chrome://extensions` and remove HeadStart. The uninstaller does not delete the cloned folder, and it does not remove the extension from Chrome.

| This computer | Double-click | What it runs |
|---|---|---|
| Mac | `setup/Uninstall Mac.command` | `python3 extension/skill/scripts/uninstall-native-host.py` |
| Windows | `setup/Uninstall Windows.bat` | `py -3`, or `python`, or `python3`, on `extension\skill\scripts\uninstall-native-host.py` |
| Linux | `setup/Uninstall Linux.sh` | `python3 extension/skill/scripts/uninstall-native-host.py` |

On every platform that helper:

- Stops the bridge only when it belongs to this copy.
- Removes the native-host registration for the same browsers the installer wrote.
- On Windows, removes those registry keys.
- On a Mac, removes the login helper.
- Removes the host program, the version snapshots, and the cache.
- Leaves the cloned folder and your Done marks in that folder.

This host name is shared with any other HeadStart on the same computer. After uninstall, that other copy needs its installer again.

## Update

**Update** appears on the extension bar when a newer version is available for this copy. Click it. The extension reloads, and the bridge starts from that version. Done marks stay on this computer.

If this folder is on the Desktop, in Documents, or in Downloads, double-click the installer once. Chrome cannot read those folders. The installer records the branch that Update follows.

## What you still set up yourself

- Git
- Python 3
- Claude Code, or another runner the panel lists
- Express LLM Gateway token
- Sign-in for OrgCS, GUS, Slack, Gmail, and Calendar on that machine

The extension does not ship those.
