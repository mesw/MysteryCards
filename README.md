# MysteryCards

A card game where the rules are hidden in the art.

**[Play in your browser →](https://mesw.github.io/MysteryCards)**

---

## What is this?

Two cards. Pick the winner — or don't. No numbers, no stats, no tooltips.
Everything you need to know is in the image: the setting, the pose, the colours.

There is a system underneath. Three of them, actually. Learning to read the cards
is the game. The full design is documented in [`CLAUDE.md`](CLAUDE.md) for those
who want to look behind the curtain.

---

## Building

Requires **Qt 6.8.3** with the `Quick`, `QuickControls2`, and `Qml` modules.
The easiest way to get started is [Qt Creator](https://www.qt.io/product/development-tools).

### Desktop

Open `CMakeLists.txt` in Qt Creator, select a desktop kit, and hit Run.

Or from the command line:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

### WebAssembly

In Qt Creator, add a WebAssembly kit (Qt 6.8.3 + Emscripten 3.1.x) and build
with the `Release` configuration.

Or from the command line with the WASM toolchain active:

```bash
qt-cmake -B build-wasm \
  -DCMAKE_TOOLCHAIN_FILE=$EMSDK/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake \
  -DCMAKE_BUILD_TYPE=Release
cmake --build build-wasm
```

---

## Notes

This project started as an excuse to try **vibe coding** — building something
real while leaning on AI assistance throughout. It was coded with
[Claude Code](https://claude.ai/code).

The artwork was generated with the [Flux](https://blackforestlabs.ai/) image model.
Using AI-generated art wasn't the first choice — time and artistic skill were both
in short supply. Apologies to any artists who'd rather see hand-crafted illustrations
here; the intent was always to replace the placeholders, and maybe someday that happens.

Built for fun. No roadmap, no guarantees.
