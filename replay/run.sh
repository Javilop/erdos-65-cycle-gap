#!/usr/bin/env bash
# Run this directory beside second/, or pass the path to the pinned second/.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
source_dir=$(cd "${1:-$here/../second}" && pwd)
python3 -IB "$here/negative.py"
python3 -IB - "$source_dir" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
pins = {
    "rates.py": "da285f7e237ce0e72cdda4620cb4562ac17054522e1635162f955b4b54474982",
    "envelope.hpp": "8fe84ee6ce50b3f12314da5fe7dbed5d984b576cb884a4f600235b8d60bfcaa7",
}
for name, pin in pins.items():
    if sha256((Path(sys.argv[1]) / name).read_bytes()).hexdigest() != pin:
        raise SystemExit("Incorrect arithmetic source " + name)
PY

build=$(mktemp -d "${TMPDIR:-/tmp}/check65.XXXXXXXX")
trap 'rm -f -- "$build/scores" "$build/bounds.dat"; rmdir -- "$build"' EXIT
cd "$build"
python3 -IB "$source_dir/rates.py"
compiler=${CXX:-c++}
flags=(-std=c++20 -Wall -Wextra -Werror -O3 -I"$source_dir")
if [[ $(uname -s) == Darwin ]]; then
    sdk=$(xcrun --show-sdk-path)
    if [[ -f "$sdk/usr/include/c++/v1/vector" ]] && "$compiler" --version | grep -q clang; then
        flags+=(-nostdinc++ -isystem "$sdk/usr/include/c++/v1")
    fi
fi
"$compiler" "${flags[@]}" "$here/scores.cpp" -o scores
python3 -IB "$here/check.py" --scores | ./scores
