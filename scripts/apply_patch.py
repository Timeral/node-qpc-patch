#!/usr/bin/env python3
"""Apply the libuv QPC clamp and Windows synchronization link fix to Node source."""

from pathlib import Path
import sys


UV_OLD = """void uv_update_time(uv_loop_t* loop) {
  uint64_t new_time = uv__hrtime(1000);
  assert(new_time >= loop->time);
  loop->time = new_time;
}
"""

UV_NEW = """void uv_update_time(uv_loop_t* loop) {
  uint64_t new_time = uv__hrtime(1000);
  /* When a thread migrates between processors whose TSCs are not synchronized,
   * QueryPerformanceCounter() risks non-monotonicity.
   *
   * Although the MSFT docs state that QueryPerformanceCounter() is monotonic,
   * in practice, we have observed bugs violating this guarantee.
   * The issue has been reported to Microsoft.
   *
   * As a workaround, if we detect non-monotonic time, we dismiss the backwards time
   * and use the last time read instead. */
  if (new_time < loop->time)
    new_time = loop->time;
  loop->time = new_time;
}
"""

CRATES_OLD = """          ['OS=="win"', {
            'libraries': [
              '-lntdll',
              '-luserenv'
            ],
"""

CRATES_NEW = """          ['OS=="win"', {
            'libraries': [
              '-lntdll',
              '-luserenv',
              '-lsynchronization'
            ],
"""


def patch_file(path: Path, old_text: str, new_text: str) -> bool:
    data = path.read_bytes()
    old = old_text.encode("utf-8")
    new = new_text.encode("utf-8")
    if old not in data:
        if new in data:
            print(f"already patched {path}")
            return True
        print(f"patch target not found in {path}", file=sys.stderr)
        return False
    path.write_bytes(data.replace(old, new, 1))
    print(f"patched {path}")
    return True


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: apply_patch.py <node-src directory>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    ok = patch_file(root / "deps/uv/src/win/core.c", UV_OLD, UV_NEW)
    ok = patch_file(root / "deps/crates/crates.gyp", CRATES_OLD, CRATES_NEW) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
