"""FF7 Archipelago location indicator.

Reads the current field name from FF7_EN.exe and writes it, together with the
matching card, to a file. The PopTracker pack receives the same value through
Archipelago data storage; this window is the check for it.

Aufruf:  python locator.py
         python locator.py --exe FF7_EN.exe --interval 0.5
"""
import argparse
import ctypes
import json
import subprocess
import sys
import time
from pathlib import Path

FIELD_NAME_ADDR = 0xCC1EF0     # current field name (same as the AP client)
GAME_MODULE_ADDR = 0xCBF9DC    # live "current_module" byte
MOD_FIELD, MOD_WORLD = 1, 3

PROCESS_VM_READ = 0x0010


def resource_path(name: str) -> Path:
    """Find a file next to the exe or inside the PyInstaller bundle."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    p = base / name
    return p if p.exists() else Path(__file__).with_name(name)


def find_pid(exe: str) -> int | None:
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", f"IMAGENAME eq {exe}", "/FO", "CSV", "/NH"],
            text=True, errors="ignore",
        )
    except Exception:
        return None
    for line in out.splitlines():
        parts = line.strip().strip('"').split('","')
        if len(parts) >= 2 and parts[1].isdigit():
            return int(parts[1])
    return None


class GameMemory:
    def __init__(self, exe: str) -> None:
        self.exe = exe
        self.pid: int | None = None
        self.handle = None

    def connect(self) -> bool:
        pid = find_pid(self.exe)
        if pid is None:
            return False
        if pid == self.pid and self.handle:
            return True
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_VM_READ, False, pid)
        if not handle:
            return False
        self.pid, self.handle = pid, handle
        return True

    def read(self, addr: int, size: int) -> bytes:
        if not self.handle:
            return b""
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t(0)
        ok = ctypes.windll.kernel32.ReadProcessMemory(
            self.handle, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)
        )
        return buf.raw[:got.value] if ok else b""

    def read_field(self) -> tuple[str, int]:
        mod = self.read(GAME_MODULE_ADDR, 1)
        module = mod[0] if mod else 0
        raw = self.read(FIELD_NAME_ADDR, 16)
        for sep in (b"\x00", b"\\"):
            i = raw.find(sep)
            if i >= 0:
                raw = raw[:i]
        field = raw.decode("ascii", "ignore")
        if module == MOD_WORLD:
            field = "world"
        return field, module


def main() -> int:
    ap = argparse.ArgumentParser(description="FF7 location indicator")
    ap.add_argument("--exe", default="ff7_en.exe", help="process name of the game")
    ap.add_argument("--interval", type=float, default=0.5, help="poll interval in seconds")
    ap.add_argument("--out", default=None, help="target file for the current location")
    args = ap.parse_args()

    mapping_path = resource_path("field_to_card.json")
    try:
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    except Exception:
        mapping = {}
    out_path = Path(args.out) if args.out else Path.cwd() / "ff7_location.json"

    mem = GameMemory(args.exe)
    print("FF7 location indicator. Press Ctrl+C to stop.")
    print(f"Process: {args.exe}   Table: {mapping_path.name}   Output: {out_path}")
    if not mapping:
        print("Note: field_to_card.json not found, cards will not be shown.")

    last = None
    connected = False
    while True:
        if not mem.connect():
            if connected or last != "__noconn__":
                print(f"Waiting for {args.exe} ...")
                last = "__noconn__"
            time.sleep(2)
            continue
        if not connected:
            print(f"Connected (PID {mem.pid}).")
            connected = True
        field, module = mem.read_field()
        card = mapping.get(field, "")
        try:
            out_path.write_text(
                json.dumps({"field": field, "card": card, "module": module, "ts": time.time()}),
                encoding="utf-8",
            )
        except OSError:
            pass
        line = f"Field: {field or '(unknown)'}  ->  Card: {card or 'none'}"
        if line != last:
            print(line)
            last = line
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nStopped.")
