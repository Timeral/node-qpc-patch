# Node.js Windows x64 build with libuv QPC clamp

This workflow builds Node.js v26.13.0 for Windows x64 with the `uv_update_time`
monotonicity workaround from libuv/libuv#5159 applied to Node's bundled libuv.

The patch replaces the assertion on `QueryPerformanceCounter()` monotonicity in
`deps/uv/src/win/core.c` with a clamp: if the counter moves backwards, the loop
keeps its previous timestamp until the counter catches up.

Trigger the `build-windows-x64` workflow manually; it uploads the patched
`node.exe` as the `node-v26.13.0-win-x64-qpc` artifact.
