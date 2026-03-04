import ctypes
from typing import Literal, Optional

from .winapi_kernel32 import kernel32
from .pipe_handle import PipeHandle
from .pipe_error import PipeError
from .winapi_constants import (
    # Pipe access modes
    PIPE_ACCESS_INBOUND,
    PIPE_ACCESS_OUTBOUND,
    PIPE_ACCESS_DUPLEX,
    # Pipe type modes
    PIPE_TYPE_BYTE,
    PIPE_TYPE_MESSAGE,
    PIPE_READMODE_BYTE,
    PIPE_READMODE_MESSAGE,
    PIPE_WAIT,
    # File flags
    FILE_FLAG_FIRST_PIPE_INSTANCE,
    # Error codes
    ERROR_PIPE_CONNECTED,
    ERROR_PIPE_NOT_CONNECTED,
    # Default values
    DEFAULT_PIPE_BUFFER_SIZE,
    # Handle
    INVALID_HANDLE_VALUE
)


class _ConnectedPipe:
    """Context manager returned by ServerPipe.connect() for automatic disconnection."""

    def __init__(self, server: "ServerPipe", pipe: PipeHandle):
        self._server = server
        self._pipe = pipe

    def __enter__(self) -> PipeHandle:
        """Return the PipeHandle for I/O operations."""
        return self._pipe

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Automatically disconnect the client when exiting the context."""
        self._server.disconnect()
        return False  # Don't suppress exceptions


class ServerPipe:
    """
    Windows named pipe server.

    Creates a new pipe instance and waits for client connections.
    After a client connects, provides the same I/O methods as ClientPipe.

    Example:
    # Context manager style (recommended)
    with ServerPipe(r'\\.\pipe\name') as server:
        with server.connect() as pipe:
            data = pipe.read(1024)
            pipe.write_all(b'response')
    # Automatically disconnects and closes

    # Manual style (Lua-compatible)
    server = ServerPipe(r'\\.\pipe\name')
    server.connect()
    data = server.read(1024)
    server.write_all(b'response')
    server.disconnect()
    server.close()
    """

    def __init__(
        self,
        name: str,
        mode: Literal['r', 'w', 'rw'] = 'rw',
        message_mode: bool = False,
        first_instance: bool = True,
        max_instances: int = 1,
        out_buffer_size: int = DEFAULT_PIPE_BUFFER_SIZE,
        in_buffer_size: int = DEFAULT_PIPE_BUFFER_SIZE
    ):
        """
        Create a new named pipe instance.

        Args:
            name: Pipe name (e.g., r'\\.\pipe\name')
            mode: Access mode:
                - 'r': Server can only read (PIPE_ACCESS_INBOUND)
                - 'w': Server can only write (PIPE_ACCESS_OUTBOUND)
                - 'rw': Server can read and write (PIPE_ACCESS_DUPLEX)
            message_mode: If True, use message mode (PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE).
                         If False, use byte mode (PIPE_TYPE_BYTE | PIPE_READMODE_BYTE).
            first_instance: If True, set FILE_FLAG_FIRST_PIPE_INSTANCE to ensure this is
                           the first (or only) instance of this pipe.
            max_instances: Maximum number of pipe instances (1-255) or PIPE_UNLIMITED_INSTANCES.
            out_buffer_size: Output buffer size (for data written by server).
            in_buffer_size: Input buffer size (for data read by server).

        Raises:
            ValueError: if mode is invalid
            PipeError: on Windows API errors
        """
        # Convert access mode to Win32 constants
        access_map = {
            'r': PIPE_ACCESS_INBOUND,
            'w': PIPE_ACCESS_OUTBOUND,
            'rw': PIPE_ACCESS_DUPLEX
        }

        if mode not in access_map:
            raise ValueError(f"mode must be 'r', 'w', or 'rw', got {mode}")

        open_mode = access_map[mode]

        # Add first instance flag if requested
        if first_instance:
            open_mode |= FILE_FLAG_FIRST_PIPE_INSTANCE

        # Configure pipe mode (type and read mode)
        pipe_mode = PIPE_WAIT  # Always blocking mode

        if message_mode:
            pipe_mode |= (PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE)
        else:
            pipe_mode |= (PIPE_TYPE_BYTE | PIPE_READMODE_BYTE)

        # Create the named pipe
        self._handle = kernel32.CreateNamedPipeW(
            name,
            open_mode,
            pipe_mode,
            max_instances,
            out_buffer_size,
            in_buffer_size,
            0,  # Default timeout (50ms on Windows, but we use blocking I/O)
            None  # Default security attributes
        )

        if self._handle == INVALID_HANDLE_VALUE:
            error = ctypes.get_last_error()
            raise PipeError.from_win32_error(error, f"Failed to create pipe '{name}'")

        self._pipe: Optional[PipeHandle] = None  # Created on connect()

    def _check_connected(self) -> PipeHandle:
        """
        Check if a client is connected and return the pipe handle.

        Raises:
            PipeError: with ERROR_PIPE_NOT_CONNECTED if no client is connected
        """
        if self._pipe is None:
            raise PipeError.from_win32_error(
                ERROR_PIPE_NOT_CONNECTED,
                "No client connected. Call connect() first."
            )
        return self._pipe

    # -------------------------------------------------------------------------
    # Server lifecycle methods
    # -------------------------------------------------------------------------

    def connect(self) -> _ConnectedPipe:
        """
        Wait for a client to connect to the pipe.

        Blocks until a client connects. If a client has already connected
        between CreateNamedPipe and this call, ConnectNamedPipe will return
        FALSE with ERROR_PIPE_CONNECTED - we treat this as success.

        Can be used as a context manager that automatically disconnects:

            with server.connect() as pipe:
                pipe.write_all(b'Hello')
                data = pipe.read(1024)
            # Client automatically disconnected here

        Returns:
            _ConnectedPipe: A context manager that yields the PipeHandle
                           for I/O operations and disconnects on exit.

        Raises:
            PipeError: on connection failure or if a client is already connected
        """
        if self._pipe is not None:
            raise PipeError("Client already connected. Call disconnect() first.", 0)

        success = kernel32.ConnectNamedPipe(
            self._handle,
            None  # Synchronous (blocking) operation
        )

        if not success:
            error = ctypes.get_last_error()
            if error != ERROR_PIPE_CONNECTED:
                raise PipeError.from_win32_error(error, "ConnectNamedPipe failed")
            # Client connected between CreateNamedPipe and ConnectNamedPipe - success

        # Create PipeHandle wrapper for the connected client
        self._pipe = PipeHandle(self._handle)

        # Return context manager with both references
        return _ConnectedPipe(self, self._pipe)

    def disconnect(self) -> None:
        """
        Disconnect the current client.

        The pipe instance remains valid and can be used again by calling connect().
        This method is idempotent - calling it when no client is connected does nothing.

        Raises:
            PipeError: on disconnect failure (other than ERROR_PIPE_NOT_CONNECTED)
        """
        if self._pipe is None:
            return  # Idempotent - nothing to do

        # Invalidate the PipeHandle first
        self._pipe.invalidate()
        self._pipe = None

        # Disconnect the actual Windows pipe
        if not kernel32.DisconnectNamedPipe(self._handle):
            error = ctypes.get_last_error()
            if error != ERROR_PIPE_NOT_CONNECTED:
                raise PipeError.from_win32_error(error, "DisconnectNamedPipe failed")
            # No client was connected - this is fine due to idempotency

    def close(self) -> None:
        """
        Explicitly close the pipe.

        If a client is connected, it will be disconnected first.
        Errors during disconnect (except ERROR_PIPE_NOT_CONNECTED) are propagated.
        Errors during CloseHandle are also propagated.
        If both operations fail, the first error is reported (Lua behavior).
        """
        if self._handle == INVALID_HANDLE_VALUE:
            return

        first_error = None

        # Disconnect if connected (idempotent)
        try:
            self.disconnect()
        except PipeError as e:
            first_error = e

        # Close the handle
        if not kernel32.CloseHandle(self._handle):
            if first_error is None:
                first_error = PipeError.from_last_error("Error during pipe close")

        self._handle = INVALID_HANDLE_VALUE

        if first_error is not None:
            raise first_error

    def __enter__(self) -> "ServerPipe":
        """
        Enter the context manager.

        Returns:
            ServerPipe: The server pipe instance for use in the context block.
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit the context manager - close the pipe.

        If a client is connected, it will be disconnected first.
        Any errors during disconnect/close are propagated.
        """
        self.close()
        return False  # Don't suppress exceptions

    def __del__(self) -> None:
        """Automatically close the pipe when garbage collected."""
        self.close()

    # -------------------------------------------------------------------------
    # I/O methods - delegated to PipeHandle with connection check
    # -------------------------------------------------------------------------

    def read(self, size: int) -> bytes:
        """Read up to size bytes from the pipe."""
        return self._check_connected().read(size)

    def read_message(self, size: int) -> tuple[bytes, bool]:
        """Read a message from the pipe (message mode)."""
        return self._check_connected().read_message(size)

    def read_exactly(self, size: int) -> bytes:
        """Read exactly size bytes from the pipe."""
        return self._check_connected().read_exactly(size)

    def write(self, data: bytes) -> int:
        """Write data to pipe (single attempt)."""
        return self._check_connected().write(data)

    def write_all(self, data: bytes) -> None:
        """Write all data to pipe, looping until complete."""
        return self._check_connected().write_all(data)

    def peek(self) -> int:
        """Get number of bytes available in pipe without reading."""
        return self._check_connected().peek()

    def flush(self) -> None:
        """Flush write buffers."""
        return self._check_connected().flush()
