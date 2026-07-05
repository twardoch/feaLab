#!/usr/bin/env bash
# this_file: install-macos.command
# Double-click installer for feaLab on macOS.

dir=${0%/*}
if [ "$dir" = "$0" ]; then
  dir="."
fi
cd "$dir" || exit 1

# feaLab shells out to HarfBuzz's hb-shape / hb-view, so it needs Homebrew.
if [ ! -x "$(command -v brew)" ]; then
  echo "# You must install Homebrew first!"
  open "https://brew.sh/"
  exit 1
fi

# Install harfbuzz if the command-line tools are missing.
if [ ! -x "$(command -v hb-view)" ]; then
  echo "# Installing 'harfbuzz'"
  brew install harfbuzz
else
  echo "# 'harfbuzz' is installed."
fi

# Install feaLab itself from this checkout.
echo "# Installing 'feaLab'"
pip install --user --upgrade .
echo "# Done!"
