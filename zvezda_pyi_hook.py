"""PyInstaller runtime hook: safe stdio for --windowed builds.

Zvezda — Simplified Stellar Structure Model
In windowed (noconsole) mode, sys.stdout / sys.stderr are None on Windows;
any print() / warnings would crash the app. This hook replaces them with a
null writer that absorbs output, and logs unhandled tracebacks to
zvezda_error.log next to the exe for diagnosis.
"""

import os
import sys


class _NullWriter:
    """Absorbs writes and exposes a tolerant file-like API."""

    def write(self, *a, **k):
        return None

    def flush(self, *a, **k):
        return None

    def writelines(self, *a, **k):
        return None

    def isatty(self):
        return False

    def fileno(self):
        raise OSError  # not a real file descriptor

    def __getattr__(self, name):
        return lambda *a, **k: None


if sys.stdout is None:
    sys.stdout = _NullWriter()
if sys.stderr is None:
    sys.stderr = _NullWriter()

# Log unhandled exceptions beside the exe for diagnosis (file created lazily,
# only when an actual unhandled exception occurs)
try:
    _log_path = os.path.join(os.path.dirname(sys.executable), "zvezda_error.log")
    _log = None

    def _zvezda_excepthook(etype, value, tb):
        global _log
        import traceback
        try:
            if _log is None:
                _log = open(_log_path, "a", encoding="utf-8", errors="replace")
            _log.write("\n===== Zvezda unhandled exception =====\n")
            traceback.print_exception(etype, value, tb, file=_log)
            _log.flush()
        except Exception:
            pass

    sys.excepthook = _zvezda_excepthook
except Exception:
    pass
