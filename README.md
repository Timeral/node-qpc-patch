# Node.js Windows x64 build with libuv QPC clamp

This workflow builds Node.js v26.13.0 for Windows x64 with two fixes:

- The `uv_update_time` monotonicity clamp from libuv/libuv#5159, applied to
  Node's bundled libuv in `deps/uv/src/win/core.c`.
- The Windows synchronization library link from nodejs/node#67590, adding
  `-lsynchronization` to `deps/crates/crates.gyp` so the Temporal Rust static
  library links `WaitOnAddress` and related futex symbols.

Trigger the `build-windows-x64` workflow manually; it uploads the patched
`node.exe` as the `node-v26.13.0-win-x64-qpc` artifact.
