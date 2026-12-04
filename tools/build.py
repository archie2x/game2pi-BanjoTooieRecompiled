#!/usr/bin/env python3
"""Cross-build Banjo-Tooie: Recompiled for the Pi on the Mac, and stage it.

Builds whatever source/ has checked out (normally the fork's game2pi branch).
The recompiled game code is committed upstream, so no ROM is needed to build;
the game reads it at run time. Game code is compiled by Homebrew Clang against
the Pi's sysroot (GAME2PI_TOOLCHAIN).

Upstream patches its submodules at build time (patches/*.patch, as its
tools/setup_deps.py does); so does this script. Two cross-build helpers:
rt64's file_to_c is built for the Mac and run through a CMake "emulator", and
the shader compiler is the Mac build of DXC (HOST_DXC, branch build/host-dxc).

Output: build/stage/{BanjoTooieRecompiled, assets/, SOURCE.txt}.
Settings (environment or ~/.config/game2pi/local.mk): GAME2PI_TOOLCHAIN.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
BUILD = ROOT / "build"
HOST = BUILD / "host-tools"
STAGE = BUILD / "stage"
LLVM = Path("/opt/homebrew/opt/llvm/bin")
# Upstream's submodule patches, as its tools/setup_deps.py applies them.
SUBMODULE_PATCHES = [("lib/N64ModernRuntime", "patches/N64ModernRuntime.patch"),
                     ("lib/rt64", "patches/rt64.patch"),
                     ("lib/N64Recomp", "patches/N64Recomp.patch")]


def setting(name):
    if os.environ.get(name):
        return os.environ[name]
    config = Path(os.environ.get("GAME2PI_CONFIG", Path.home() / ".config/game2pi/local.mk"))
    for line in config.read_text().splitlines() if config.exists() else ():
        key, sep, value = line.partition("=")
        if sep and key.strip() == name:
            return value.strip()
    return None


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--jobs", type=int, default=8)
args = parser.parse_args()
toolchain = setting("GAME2PI_TOOLCHAIN")
if not toolchain:
    parser.error("set GAME2PI_TOOLCHAIN (see --help)")
SYSROOT = Path(toolchain).resolve().parents[1] / "sysroot"


def run(*command, **kwargs):
    print("Running:", " ".join(map(str, command)), flush=True)
    return subprocess.run([str(part) for part in command], check=True, **kwargs)


def apply_patch(directory, patch):
    def check(*flags):
        return subprocess.run(["git", "apply", "--check", *flags, str(patch)], cwd=directory,
                              capture_output=True).returncode == 0
    if check("--reverse"):
        return
    if not check():
        raise SystemExit(f"{patch} neither applies nor is applied in {directory}; "
                         "reset that submodule (git -C source submodule foreach git checkout .)")
    run("git", "apply", patch, cwd=directory)


if not (SYSROOT / "usr/include/SDL2/SDL.h").exists():
    parser.error("the toolchain's sysroot is missing; extract it first (gamepi toolchain/README.md)")
# Submodules are dirty by design (patched below); the project itself must be clean.
if subprocess.check_output(["git", "-C", SOURCE, "status", "--porcelain", "--untracked-files=no",
                            "--ignore-submodules=dirty"], text=True).strip():
    parser.error("source/ has uncommitted changes; commit them on a branch first")
run("git", "-C", SOURCE, "submodule", "update", "--init", "--recursive")
for directory, patch in SUBMODULE_PATCHES:
    apply_patch(SOURCE / directory, SOURCE / patch)

HOST.mkdir(parents=True, exist_ok=True)
run("/usr/bin/clang++", "-std=c++17", "-O2", SOURCE / "lib/rt64/src/tools/file_to_c/file_to_c.cpp",
    "-o", HOST / "file_to_c")
runner = HOST / "run-host-tool"
runner.write_text(f'#!/bin/sh\n# Run the Mac build of the target tool CMake asks for.\n'
                  f'tool="{HOST}/$(basename "$1")"\nshift\nexec "$tool" "$@"\n')
runner.chmod(0o755)

version = subprocess.check_output(["git", "-C", SOURCE, "describe", "--tags", "--abbrev=0"], text=True).strip()
dxc = SOURCE / "lib/rt64/src/contrib/dxc"
run("cmake", "-S", SOURCE, "-B", BUILD / "cmake", "-G", "Ninja",
    f"-DCMAKE_TOOLCHAIN_FILE={toolchain}", "-DCMAKE_BUILD_TYPE=Release",
    f"-DCMAKE_CROSSCOMPILING_EMULATOR={runner}",
    f"-DHOST_DXC=DYLD_LIBRARY_PATH={dxc}/lib/arm64;{dxc}/bin/arm64/dxc-macos",
    f"-DBT_VERSION={version.lstrip('v')}")
run("cmake", "--build", BUILD / "cmake", "--target", "BanjoTooieRecompiled", "--parallel", args.jobs)

shutil.rmtree(STAGE, ignore_errors=True)
STAGE.mkdir(parents=True)
run(LLVM / "llvm-strip", "--strip-debug", "-o", STAGE / "BanjoTooieRecompiled", BUILD / "cmake/BanjoTooieRecompiled")
shutil.copytree(SOURCE / "assets", STAGE / "assets")
head = subprocess.check_output(["git", "-C", SOURCE, "rev-parse", "HEAD"], text=True).strip()
(STAGE / "SOURCE.txt").write_text(f"https://github.com/archie2x-upstream/BanjoTooieRecompiled\ngame2pi {head}\n")
print("Staged:", STAGE)
