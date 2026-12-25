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
    if sys.platform != "win32":
        import plistlib

        p = login_file()
        if not enabled:
            p.unlink(missing_ok=True)
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        if sys.platform == "darwin":
            p.write_bytes(
                plistlib.dumps(
                    dict(
                        Label="org.miu.app", ProgramArguments=command(), RunAtLoad=True
                    )
                )
            )
        else:
            import json

            p.write_text(
                "[Desktop Entry]\nType=Application\nName=Miu\nExec="
                + " ".join(json.dumps(x) for x in command())
                + "\n"
            )
        return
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


def foreground():
    return ctypes.windll.user32.GetForegroundWindow() if sys.platform == "win32" else 0


def insert(target, text):
    if not target or foreground() != target:
        return False
    from pynput.keyboard import Controller

    kb = Controller()
    for char in text.replace("\n", " ").replace("\r", " "):
        if foreground() != target:
            return False
        if char.isprintable():
            kb.type(char)
    return True


def register_keys(hwnd):
    registered = {}
    for identifier, letter, action in [
        (0x4351, "M", "capture"),
        (0x4352, "D", "dictate"),
    ]:
        # MOD_NOREPEAT | MOD_CONTROL | MOD_ALT
        if ctypes.windll.user32.RegisterHotKey(
            ctypes.c_void_p(hwnd), identifier, 0x4003, ord(letter)
        ):
            registered[identifier] = action
    return registered


def unregister_keys(hwnd, bindings):
    for identifier in bindings:
        ctypes.windll.user32.UnregisterHotKey(ctypes.c_void_p(hwnd), identifier)


def key_message(message, bindings):
    from ctypes.wintypes import MSG

    msg = MSG.from_address(int(message))
    if msg.message == 0x0312:
        return bindings.get(msg.wParam)
    return None


def login_file():
    return Path.home() / (
        "Library/LaunchAgents/org.miu.app.plist"
        if sys.platform == "darwin"
        else ".config/autostart/miu.desktop"
    )
