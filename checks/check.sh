#!/bin/sh
set -eu
unset PYTHONOPTIMIZE PYTHONPATH
cd "$(dirname "$0")"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/erdos65.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
python3 -B divisors.py
python3 -B cutoffs.py
python3 -B small_large.py
python3 -B patterns.py
python3 -B tables.py > "$tmp/input"
python3 -B support.py >> "$tmp/input"
set -- -std=c++17 -Wall -Wextra -pedantic -O3
if [ "${CHECK_SANITIZERS:-0}" = 1 ]; then
    set -- "$@" -O2 -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer
fi
if [ "$(uname -s)" = Darwin ] && command -v xcrun >/dev/null 2>&1; then
    headers="$(xcrun --show-sdk-path)/usr/include/c++/v1"
    if [ -d "$headers" ]; then
        set -- -isystem "$headers" "$@"
    fi
fi
"${CXX:-c++}" "$@" verify.cpp -o "$tmp/verify"
"$tmp/verify" < "$tmp/input"
