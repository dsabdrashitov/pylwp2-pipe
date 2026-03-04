import ctypes
from typing import Literal

from .winapi_kernel32 import kernel32
from .pipe_handle import PipeHandle
from .pipe_error import PipeError
from .winapi_constants import (
    GENERIC_READ,
    GENERIC_WRITE,
    NO_SHARE,
    OPEN_EXISTING,
    SYNCHRONOUS,
    INVALID_HANDLE_VALUE
)


class ClientPipe:
    """
    Windows named pipe client.

    Opens an existing pipe and provides methods for communication.
    The pipe is automatically closed when the object is garbage collected
    or used as a context manager.

    Example:
        with ClientPipe(r'\\\\.\\pipe\\name', 'rw') as pipe:
            data = pipe.read(1024)
            pipe.write_all(b'response')
    """

    def __init__(self, name: str, access: Literal['r', 'w', 'rw'] = 'rw'):
        """
        Open a connection to an existing named pipe.

        Args:
            name: Pipe name (e.g., r'\\.\pipe\name')
            access: Access type - 'r' (read-only), 'w' (write-only), or 'rw' (read-write)

        Raises:
            ValueError: if access is invalid
            PipeError: on Windows API errors (pipe not found, access denied, etc.)
        """
        # Convert access string to Win32 constants
        access_map = {
            'r': GENERIC_READ,
            'w': GENERIC_WRITE,
            'rw': GENERIC_READ | GENERIC_WRITE
        }

        if access not in access_map:
            raise ValueError(f"access must be 'r', 'w', or 'rw', got {access}")

        # Open the pipe using CreateFileW (Unicode version)
        self._handle = kernel32.CreateFileW(
            name,
            access_map[access],
            NO_SHARE,  # Exclusive access for pipes
            None,  # Default security attributes
            OPEN_EXISTING,  # Pipe must already exist
            SYNCHRONOUS,  # Synchronous I/O
            None  # No template file
        )

        if self._handle == INVALID_HANDLE_VALUE:
            error = ctypes.get_last_error()
            raise PipeError.from_win32_error(error, f"Failed to open pipe '{name}'")

        # Create PipeHandle wrapper for I/O operations
        self._pipe = PipeHandle(self._handle)

    def __enter__(self) -> PipeHandle:
        """
        Enter the context manager.

        Returns:
            PipeHandle: The handle object for I/O operations.
                      The handle becomes invalid after the context block.
        """
        return self._pipe

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit the context manager - close the pipe."""
        self.close()
        return False  # Don't suppress exceptions

    def close(self) -> None:
        """
        Explicitly close the pipe connection.

        After closing, the PipeHandle becomes invalid and should not be used.
        Subsequent calls to close are ignored.
        """
        if self._handle != INVALID_HANDLE_VALUE:
            # First invalidate the PipeHandle so any pending operations fail fast
            self._pipe.invalidate()
            # Then close the actual Windows handle
            kernel32.CloseHandle(self._handle)
            self._handle = INVALID_HANDLE_VALUE

    def __del__(self) -> None:
        """Automatically close the pipe when garbage collected."""
        self.close()

    # -------------------------------------------------------------------------
    # I/O methods - delegated to PipeConnection
    # -------------------------------------------------------------------------

    def read(self, size: int) -> bytes:
        """Read up to size bytes from the pipe."""
        return self._pipe.read(size)

    def read_message(self, size: int) -> tuple[bytes, bool]:
        """Read a message from the pipe (message mode)."""
        return self._pipe.read_message(size)

    def read_exactly(self, size: int) -> bytes:
        """Read exactly size bytes from the pipe."""
        return self._pipe.read_exactly(size)

    def write(self, data: bytes) -> int:
        """Write data to pipe (single attempt)."""
        return self._pipe.write(data)

    def write_all(self, data: bytes) -> None:
        """Write all data to pipe, looping until complete."""
        return self._pipe.write_all(data)

    def peek(self) -> int:
        """Get number of bytes available in pipe without reading."""
        return self._pipe.peek()

    def flush(self) -> None:
        """Flush write buffers."""
        return self._pipe.flush()
