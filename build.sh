#!/bin/sh
# Build the website from src/: validates the cards, then writes index.html.
set -e
cd "$(dirname "$0")"
mkdir -p build
(cd src && python3 build.py data.py ../build/artifact.html)
python3 -I web/make_web.py build/artifact.html index.html
cp src/rbasics/birds.csv birds.csv
