#!/usr/bin/env bash
# Run from a fresh build directory under this checkout. Network-free.
set -euo pipefail
cd "$(dirname "$0")"
source_dir=$PWD
build_dir=$(mktemp -d "$source_dir/replay.XXXXXXXX")
echo "Build directory $build_dir" >&2
cd "$build_dir"
compiler=${CXX:-c++}
compile=(-std=c++20 -Wall -Wextra -Werror)
if [[ $(uname -s) == Darwin ]]; then
    sdk=$(xcrun --show-sdk-path)
    if [[ -f "$sdk/usr/include/c++/v1/vector" ]] && "$compiler" --version | grep -q clang; then
        compile+=(-nostdinc++ -isystem "$sdk/usr/include/c++/v1")
    fi
fi
if [[ ${SANITIZE:-0} == 1 ]]; then
    compile+=(-O1 -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all)
else
    compile+=(-O3)
fi
if [[ $# == 0 ]]; then
    python3 -I -B "$source_dir/outer.py"
fi
python3 -I -B "$source_dir/cells.py"
python3 -I -B "$source_dir/rates.py"
"$compiler" "${compile[@]}" "$source_dir/spot.cpp" -o spot
./spot | python3 -I -B "$source_dir/spot.py"
"$compiler" "${compile[@]}" "$source_dir/middle.cpp" -o middle
./middle "$@"
