import ctypes
from typing import Optional

from .winapi_kernel32 import kernel32
from .winapi_constants import (
    FORMAT_MESSAGE_ALLOCATE_BUFFER,
    FORMAT_MESSAGE_FROM_SYSTEM,
    FORMAT_MESSAGE_IGNORE_INSERTS,
    INVALID_HANDLE_VALUE,
    ERROR_INVALID_HANDLE
)


class PipeError(Exception):
    """
    Exception raised for Windows named pipe errors.

    Attributes:
        win32_error: Windows error code from GetLastError()
    """

    def __init__(self, message: str, win32_error: int = 0):
        self.win32_error = win32_error
        # Format as in Lua version: "[code] message"
        formatted = f"[{win32_error}] {message}" if win32_error else message
        super().__init__(formatted)

    @classmethod
    def from_last_error(cls, extra_message: Optional[str] = None) -> "PipeError":
        """
        Create from last Windows error.

        IMPORTANT: Must be called immediately after the WinAPI call that failed.
        """
        return cls.from_win32_error(ctypes.get_last_error(), extra_message)

    @classmethod
    def from_win32_error(cls, error_code: int, extra_message: Optional[str] = None) -> "PipeError":
        """Create from specific Windows error code."""
        message = _get_windows_error_message(error_code)
        if extra_message:
            message = f"{extra_message}: {message}"
        return cls(message, error_code)

    @classmethod
    def check_handle_valid(cls, handle: int) -> None:
        """Raise PipeError if handle is invalid."""
        if handle == INVALID_HANDLE_VALUE:
            raise PipeError.from_win32_error(ERROR_INVALID_HANDLE)


def _get_windows_error_message(error_code: int) -> str:
    """
    Get Windows error message using Unicode FormatMessageW.

    FormatMessageW returns UTF-16, but c_wchar_p.value automatically
    converts to Python str (Unicode).
    """
    if error_code == 0:
        return "No error"

    # Buffer for FormatMessageW (wchar_t*)
    buf = ctypes.c_wchar_p()

    chars = kernel32.FormatMessageW(
        FORMAT_MESSAGE_ALLOCATE_BUFFER | FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
        None,
        error_code,
        0,  # 0 = system default language
        ctypes.byref(buf),
        0,
        None
    )

    try:
        if chars > 0 and buf.value:
            # buf.value is already a Python Unicode string
            return buf.value.strip()
        return f"Unknown error (code: {error_code})"
    finally:
        # IMPORTANT: Free memory allocated by Windows
        if buf.value:
            kernel32.LocalFree(buf)
