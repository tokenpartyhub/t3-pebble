#!/bin/sh
set -eu
cd "$(dirname "$0")"
make mac
exec output/bin/t3-pebble-mac
