"""Small stand-ins for Linux-only habits in the Pi's code. app.py uses these on Windows."""
import ctypes
import io
import os
import re
import time


def fix_dates():
    """"%-d" (a day without its zero) only works on Linux. Windows writes it "%#d". datetime uses time.strftime too."""
    real = time.strftime
    time.strftime = lambda form, *t: real(re.sub(r"(?<!%)((?:%%)*)%-(?=[A-Za-z])", r"\1%#", form), *t)


class Memory(ctypes.Structure):
    _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("total", "free", "a", "b", "c", "d", "e")]


def open_like_linux(path, *a, **kw):
    """The health card and the memory watchdog read these two Linux files."""
    if path == "/proc/meminfo":
        m = Memory(size=ctypes.sizeof(Memory))
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return io.StringIO("MemTotal: %d kB\nMemAvailable: %d kB\n" % (m.total // 1024, m.free // 1024))
    if path == "/proc/uptime":
        ctypes.windll.kernel32.GetTickCount64.restype = ctypes.c_ulonglong
        return io.StringIO("%.1f 0\n" % (ctypes.windll.kernel32.GetTickCount64() / 1000))
    return open(path, *a, **kw)


def fix_fonts():
    import moretools
    import picedit
    from PIL import ImageFont
    fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    bold = next((f for f in (os.path.join(fonts, n) for n in ("arialbd.ttf", "segoeuib.ttf", "verdanab.ttf")) if os.path.exists(f)), None)
    if bold:
        picedit.FONTS.append(bold)
        moretools._font = lambda px: ImageFont.truetype(bold, px)
    real = ImageFont.truetype

    def truetype(font=None, size=10, *a, **kw):
        if isinstance(font, str) and font.startswith("/usr/share/fonts") and bold:
            font = os.path.join(fonts, "arial.ttf") if os.path.exists(os.path.join(fonts, "arial.ttf")) else bold
        return real(font, size, *a, **kw)
    ImageFont.truetype = truetype


def fix_the_rest(server):
    import kiwix
    server.open = open_like_linux
    kiwix.DIRS = [os.path.expanduser("~/kiwix")]                # (it splits a list at ":", which cuts "C:\..." in half)
    fix_fonts()
