import ctypes
import subprocess
import sys
from pathlib import Path


def command():
    return [sys.executable] + (
        []
        if getattr(sys, "frozen", False)
        else [str(Path(__file__).with_name("main.py"))]
    )


def startup(enabled):
    if sys.platform == "win32":
        import winreg

        with winreg.CreateKey(
            winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"
        ) as k:
            if enabled:
                winreg.SetValueEx(
                    k, "Miu", 0, winreg.REG_SZ, subprocess.list2cmdline(command())
                )
            else:
                try:
                    winreg.DeleteValue(k, "Miu")
                except FileNotFoundError:
                    pass


def fullscreen():
    if sys.platform != "win32":
        return False
    state = ctypes.c_int()
    return ctypes.windll.shell32.SHQueryUserNotificationState(
        ctypes.byref(state)
    ) == 0 and state.value in (2, 3, 4)
