# HeadStart

<<<<<<< HEAD
Chrome extension for an engineer’s shift. Version **1.12.0**.
=======
Chrome extension for an engineer’s shift. Version **1.12.2**.
>>>>>>> de4fb1d (Treat Assembled Break as in adherence for any Omni status.)

It brings cases, GUS, Slack, mail, and the calendar onto one page for the shift. You run it at the start, mid-day, and before you log off.

## Install

Git and Python 3 must already be on this computer. This repository does not install them. It also does not install Claude Code, or the OrgCS, Slack, Gmail, or Calendar logins.

Click **Code**, clone this repository, then run `setup-headstart.py`.

```bash
git clone -bdev https://github.com/kkgarai/HeadStart.git
cd HeadStart
python3 setup-headstart.py
```

On Windows, from that same folder, run `py -3 setup-headstart.py`.

The script updates this clone, asks which installed browser to use, and registers a local helper for that browser. It opens that browser’s extensions page and prints the folder to load. The folder contains `manifest.json`.

Turn on **Developer mode**, click **Load unpacked**, and choose that folder. Then click the HeadStart toolbar icon.

The helper serves the planner page on this machine. It does not keep running after the browser quits. On a Mac it also adds a login helper for that same purpose. It does not install a browser. It does not read a password. The Express token, OrgCS, Slack, and Google stay on that computer.

## First run

Open HeadStart.

1. For the Express token, click **Use DevBar**, or let it fill in if it is already on this computer.
2. Pick the model and the runner.
3. Sign in to OrgCS, GUS, Slack, Gmail, and Calendar only if AI Suite has not already done that.
4. Click **Run Planner**.

The same steps are on the [HeadStart canvas](https://salesforce.enterprise.slack.com/docs/T01G0063H29/F0C3D408Y4V).

If the bridge has stopped, double-click Setup in the `setup` folder, or run `python3 extension/skill/scripts/install-native-host.py` from this folder.

## Uninstall the host

From this folder, run:

```bash
python3 extension/skill/scripts/uninstall-native-host.py
```

On Windows, run `py -3 extension\skill\scripts\uninstall-native-host.py`.

Then open `chrome://extensions` and remove HeadStart. That script does not delete the cloned folder, and it does not remove the extension from the browser.

On every platform the script:

- Stops the bridge only when it belongs to this copy.
- Removes the native-host registration for the same browsers setup wrote.
- On Windows, removes those registry keys.
- On a Mac, removes the login helper.
- Removes the host program, the version snapshots, and the cache.
- Leaves the cloned folder and your Done marks in that folder.

This host name is shared with any other HeadStart on the same computer. After uninstall, that other copy needs `python3 setup-headstart.py` again.

## Update

**Update** appears on the extension bar when a newer version is available for this copy. Click it. The extension reloads, and the bridge starts from that version. Done marks stay on this computer.

## What you still set up yourself

- Git
- Python 3
- Claude Code, or another runner the panel lists
- Express LLM Gateway token
- Sign-in for OrgCS, GUS, Slack, Gmail, and Calendar on that machine

The extension does not ship those.
