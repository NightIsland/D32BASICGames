#!/bin/sh
# Get everything needed to run and test the games on a Linux machine:
#   jnext       the Next emulator           https://github.com/jorgegv/jnext
#   sjasmplus   the assembler               https://github.com/z00m128/sjasmplus
#   D32BASIC    beside this repository, and its test build
#
# Ready-made jnext and sjasmplus are taken from $D32_TOOLS if they are there
# and work. Otherwise they are built from source (about 6 minutes) and put there.
#
#   sh tools/setup.sh            use what there is, build what is missing
#   sh tools/setup.sh --rebuild  build the latest jnext again
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
TOOLS=${D32_TOOLS:-/mnt/project-files/tools}
[ -d /mnt/project-files/ ] || TOOLS=${D32_TOOLS:-$HOME/.d32tools}
D32BASIC=${D32BASIC:-$(dirname "$HERE")/D32BASIC}
WORK=${TMPDIR:-/tmp}/d32tools
BIN=$HERE/build/bin
SDL=3.4.16
SDLSUM=7322236cd12090c3eb40b9728be4d49c76f66ad17d04369584d4ecad5cf77c68
mkdir -p "$TOOLS" "$WORK" "$BIN"

take() {        # copy a ready-made tool here, if it runs
    [ -f "$TOOLS/$1" ] && cp "$TOOLS/$1" "$BIN/$1" && chmod +x "$BIN/$1" &&
        "$BIN/$1" --version >/dev/null 2>&1
}

if ! take sjasmplus; then
    rm -rf "$WORK/sjasmplus"
    git clone -q --depth 1 --recursive https://github.com/z00m128/sjasmplus "$WORK/sjasmplus"
    make -C "$WORK/sjasmplus" -j"$(nproc)" >"$WORK/sjasmplus.log" 2>&1
    cp "$WORK/sjasmplus/sjasmplus" "$TOOLS/"
    take sjasmplus
fi

if [ "$1" = --rebuild ] || ! take jnext; then
    # Needs cmake, ninja, g++, libpng, zlib, and the headers of curl and OpenSSL
    if [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null; then
        apt-get update -qq
        apt-get install -y -qq cmake ninja-build g++ libpng-dev zlib1g-dev \
            libcurl4-openssl-dev libssl-dev >/dev/null
    fi
    cd "$WORK"
    if [ ! -d sdl ]; then       # SDL3 without a window system: jnext runs headless
        curl -fsSL -o sdl.tgz \
            "https://github.com/libsdl-org/SDL/releases/download/release-$SDL/SDL3-$SDL.tar.gz"
        echo "$SDLSUM  sdl.tgz" | sha256sum -c -
        tar xzf sdl.tgz
        cmake -G Ninja -S "SDL3-$SDL" -B sdl-build -DCMAKE_BUILD_TYPE=Release \
            -DCMAKE_INSTALL_PREFIX="$WORK/sdl" -DSDL_SHARED=OFF -DSDL_STATIC=ON \
            -DSDL_UNIX_CONSOLE_BUILD=ON -DSDL_X11=OFF -DSDL_WAYLAND=OFF \
            -DSDL_TESTS=OFF -DSDL_TEST_LIBRARY=OFF >sdl.log 2>&1
        ninja -C sdl-build install >>sdl.log 2>&1
    fi
    rm -rf jnext
    git clone -q --depth 1 https://github.com/jorgegv/jnext
    cmake -G Ninja -S jnext -B jnext/build -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_PREFIX_PATH="$WORK/sdl" -DENABLE_QT_UI=OFF -DENABLE_DEBUGGER=OFF \
        -DENABLE_TESTS=OFF -DJNEXT_WERROR=OFF -DJNEXT_ENABLE_LTO=OFF >jnext.log 2>&1
    ninja -C jnext/build >>jnext.log 2>&1
    cp jnext/build/jnext "$TOOLS/"
    take jnext
fi

[ -d "$D32BASIC" ] || git clone -q https://github.com/NightIsland/D32BASIC "$D32BASIC"
PATH=$BIN:$PATH make -C "$D32BASIC" build/d32basic-test.nex build/d32basic.nex >"$WORK/d32basic.log" 2>&1 ||
    { tail -20 "$WORK/d32basic.log"; exit 1; }
"$BIN/jnext" --version | head -1
echo "Ready. Try: python3 tools/play.py android --shot 500"
