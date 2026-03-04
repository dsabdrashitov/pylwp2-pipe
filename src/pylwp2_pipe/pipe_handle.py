import ctypes
from ctypes import wintypes

from .winapi_kernel32 import kernel32
from .pipe_error import PipeError
from .winapi_constants import (
    INVALID_HANDLE_VALUE,
    ERROR_MORE_DATA
)


class PipeHandle:
    """
    RAII wrapper for Windows pipe handle.

    Encapsulates all common pipe operations.
    ClientPipe and ServerPipe delegate all common methods to an instance of this class.
    """

    def __init__(self, handle: int):
        """
        Initialize with a Windows handle.

        Args:
            handle: Windows HANDLE value (can be INVALID_HANDLE_VALUE)
        """
        self._handle = handle

    @property
    def valid(self) -> bool:
        """Check if handle is valid (not INVALID_HANDLE_VALUE)."""
        return self._handle != INVALID_HANDLE_VALUE

    def invalidate(self) -> None:
        """Mark this connection as invalid."""
        self._handle = INVALID_HANDLE_VALUE

    # -------------------------------------------------------------------------
    # Read operations
    # -------------------------------------------------------------------------

    def read(self, size: int) -> bytes:
        """
        Read up to size bytes from the pipe.

        Designed for byte mode or when message boundaries are not important.

        Args:
            size: Maximum number of bytes to read

        Returns:
            bytes: Data read from the pipe

        Raises:
            PipeError: on any pipe error, including ERROR_MORE_DATA
        """
        PipeError.check_handle_valid(self._handle)

        if size < 0:
            raise ValueError(f"size must be non-negative, got {size}")

        # Buffer for data
        buffer = ctypes.create_string_buffer(size)
        bytes_read = wintypes.DWORD(0)

        # ReadFile call
        success = kernel32.ReadFile(
            self._handle,
            buffer,
            size,
            ctypes.byref(bytes_read),
            None
        )

        if not success:
            error = ctypes.get_last_error()
            raise PipeError.from_win32_error(error, "ReadFile failed")

        # Successful read
        return buffer.raw[:bytes_read.value]

    def read_message(self, size: int) -> tuple[bytes, bool]:
        """
        Read a message from the pipe (message mode).

        Returns (data, incomplete) where incomplete=True means the message
        was larger than size and more data remains to be read.

        Args:
            size: Maximum number of bytes to read

        Returns:
            tuple: (bytes data, bool incomplete)

        Raises:
            PipeError: on pipe errors other than ERROR_MORE_DATA
                      (ERROR_MORE_DATA is handled gracefully)
        """
        PipeError.check_handle_valid(self._handle)

        if size < 0:
            raise ValueError(f"size must be non-negative, got {size}")

        # Buffer for data
        buffer = ctypes.create_string_buffer(size)
        bytes_read = wintypes.DWORD(0)

        # ReadFile call
        success = kernel32.ReadFile(
            self._handle,
            buffer,
            size,
            ctypes.byref(bytes_read),
            None
        )

        if not success:
            error = ctypes.get_last_error()
            if error == ERROR_MORE_DATA:
                # Partial message - return data and incomplete flag
                return buffer.raw[:bytes_read.value], True
            # For all other errors (including BROKEN), just raise
            raise PipeError.from_win32_error(error, "ReadFile failed")

        # Complete message or empty read
        return buffer.raw[:bytes_read.value], False

    def read_exactly(self, size: int) -> bytes:
        """
        Read exactly size bytes, ignoring message boundaries.

        Loops until the buffer is full. In message mode, this will read
        across message boundaries to satisfy the exact size requirement.

        Args:
            size: Exact number of bytes to read (must be >= 0)

        Returns:
            bytes: Exactly size bytes

        Raises:
            PipeError: on read failure (including broken pipe)
        """
        PipeError.check_handle_valid(self._handle)

        if size < 0:
            raise ValueError(f"size must be non-negative, got {size}")

        if size == 0:
            bytes_read = wintypes.DWORD(0)
            # Zero-byte read - behavior matches Lua version: any error is propagated
            success = kernel32.ReadFile(
                self._handle,
                None,
                0,
                ctypes.byref(bytes_read),
                None
            )
            if not success:
                error = ctypes.get_last_error()
                raise PipeError.from_win32_error(error, "ReadFile failed")
            return b''

        # Buffer for result
        buffer = bytearray(size)
        total_read = 0

        while total_read < size:
            bytes_read = wintypes.DWORD(0)
            remaining = size - total_read

            # Create temporary buffer that writes directly into our result buffer
            chunk = (ctypes.c_char * remaining).from_buffer(buffer, total_read)

            success = kernel32.ReadFile(
                self._handle,
                chunk,
                remaining,
                ctypes.byref(bytes_read),
                None
            )

            if not success:
                error = ctypes.get_last_error()
                if error == ERROR_MORE_DATA:
                    # In message mode this is normal - we read part of a message
                    # but not the full buffer, continue reading
                    total_read += bytes_read.value
                    continue
                # For all other errors (including BROKEN), raise
                raise PipeError.from_win32_error(
                    error,
                    f"ReadFile failed after reading {total_read} of {size} bytes"
                )

            if bytes_read.value == 0:
                # Pipe closed but no ERROR_BROKEN_PIPE was returned.
                # This can occur in certain edge cases (e.g., pipe server disconnecting).
                # Note: ERROR_MORE_DATA was already handled in the error branch above.
                raise PipeError(
                    f"Read returned 0 bytes after reading {total_read} of {size} bytes"
                )

            total_read += bytes_read.value

        return bytes(buffer)

    # -------------------------------------------------------------------------
    # Write operations
    # -------------------------------------------------------------------------

    def write(self, data: bytes) -> int:
        """
        Write data to pipe (single attempt).

        Args:
            data: Bytes to write

        Returns:
            int: Number of bytes actually written (it may be less than len(data))

        Raises:
            TypeError: if data is not bytes
            PipeError: on write failure
        """
        PipeError.check_handle_valid(self._handle)

        if not isinstance(data, bytes):
            raise TypeError(f"data must be bytes, got {type(data).__name__}")

        bytes_written = wintypes.DWORD(0)

        success = kernel32.WriteFile(
            self._handle,
            data,
            len(data),
            ctypes.byref(bytes_written),
            None
        )

        if not success:
            error = ctypes.get_last_error()
            raise PipeError.from_win32_error(error, "WriteFile failed")

        # Check for zero-byte write when input length > 0
        # This matches Lua behavior: if len>0 and written==0, it's an error
        if len(data) > 0 and bytes_written.value == 0:
            raise PipeError(
                f"WriteFile wrote 0 bytes (requested {len(data)} bytes)"
            )

        return bytes_written.value

    def write_all(self, data: bytes) -> None:
        """
        Write all data to pipe, looping until complete.

        Args:
            data: Bytes to write

        Raises:
            TypeError: if data is not bytes
            PipeError: on write failure (including broken pipe)
        """
        PipeError.check_handle_valid(self._handle)

        if not isinstance(data, bytes):
            raise TypeError(f"data must be bytes, got {type(data).__name__}")

        if len(data) == 0:  # Zero-byte write - just check if pipe is alive
            # Try to write zero bytes - any error means pipe is dead
            self.write(data)
            return

        total_written = 0
        data_len = len(data)

        while total_written < data_len:
            written = self.write(data[total_written:])
            if written == 0:
                # This shouldn't happen - write() should raise on zero write with non-zero input
                raise PipeError(
                    f"write_all failed: wrote 0 bytes (total {total_written} of {data_len})"
                )
            total_written += written
        return

    # -------------------------------------------------------------------------
    # Other operations
    # -------------------------------------------------------------------------

    def peek(self) -> int:
        """
        Get number of bytes available in pipe without reading.

        Returns:
            int: Number of bytes available

        Raises:
            PipeError: on peek failure
        """
        PipeError.check_handle_valid(self._handle)

        bytes_avail = wintypes.DWORD(0)

        success = kernel32.PeekNamedPipe(
            self._handle,
            None,  # No buffer, just peek
            0,     # Buffer size 0
            None,  # No bytes read
            ctypes.byref(bytes_avail),
            None   # No bytes left in message
        )

        if not success:
            raise PipeError.from_last_error("PeekNamedPipe failed")

        return bytes_avail.value

    def flush(self) -> None:
        """
        Flush write buffers.

        Raises:
            PipeError: on flush failure
        """
        PipeError.check_handle_valid(self._handle)

        if not kernel32.FlushFileBuffers(self._handle):
            raise PipeError.from_last_error("FlushFileBuffers failed")
