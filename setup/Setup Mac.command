#!/bin/bash
cd "$(dirname "$0")" || exit 1
if [ ! -f "$PWD/manifest.json" ] && [ -f "$PWD/../manifest.json" ]; then
  cd "$PWD/.." || exit 1
fi
python3 extension/skill/scripts/install-native-host.py
status=$?
echo
if [ "$status" -eq 0 ]; then
  echo "Setup finished. Go back to Chrome and click the toolbar icon."
else
  echo "Setup did not finish. Read the message above."
fi
echo
read -r -p "Press Return to close..."
exit "$status"
