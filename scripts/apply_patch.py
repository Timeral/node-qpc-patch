#!/usr/bin/env python3
"""Apply the libuv QPC monotonicity clamp to Node's bundled libuv source."""

from pathlib import Path
import sys


OLD = """void uv_update_time(uv_loop_t* loop) {
  uint64_t new_time = uv__hrtime(1000);
  assert(new_time >= loop->time);
  loop->time = new_time;
}
"""

NEW = """void uv_update_time(uv_loop_t* loop) {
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


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: apply_patch.py <path/to/deps/uv/src/win/core.c>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    data = path.read_bytes()
    old = OLD.encode("utf-8")
    new = NEW.encode("utf-8")
    if old not in data:
        print(f"uv_update_time block not found in {path}", file=sys.stderr)
        return 1
    path.write_bytes(data.replace(old, new, 1))
    print(f"patched {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
