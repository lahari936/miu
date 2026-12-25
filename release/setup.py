import ctypes
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    if (
        ctypes.windll.user32.MessageBoxW(
            None,
            "Install Miu 0.1.0 preview for this account? This build is unsigned.",
            "Miu",
            0x24,
        )
        == 6
    ):
        buf = ctypes.create_unicode_buffer(32768)
        if not ctypes.windll.kernel32.GetSystemDirectoryW(buf, len(buf)):
            sys.exit(1)
        sys.exit(
            subprocess.call(
                [
                    str(Path(buf.value) / "msiexec.exe"),
                    "/i",
                    str(Path(__file__).with_name("Miu-0.1.0-x64-unsigned.msi")),
                    "/passive",
                ]
            )
        )
