# AI_CONTEXT.md – pylwp2-pipe

This file provides essential context for AI assistants when working with the `pylwp2-pipe` library. It summarises the library's purpose, API, and usage patterns.

## Overview

`pylwp2-pipe` is a Python port of [lua-win-pipe-v2](https://github.com/dsabdrashitov/lua-win-pipe-v2), a lightweight wrapper around Windows Named Pipes. It offers a synchronous, blocking interface using only the Python standard library (`ctypes`). The library is designed for Windows only.

**Version:** 2.2.0 (matching the original Lua library)

## Installation

From GitHub:
```bash
pip install git+https://github.com/yourusername/pylwp2-pipe.git
```

## Core Components

### 1. `ServerPipe` – creates a named pipe instance and waits for clients

```python
from pylwp2_pipe import ServerPipe

server = ServerPipe(
    name: str,
    mode: Literal['r','w','rw'] = 'rw',
    message_mode: bool = False,
    first_instance: bool = True,
    max_instances: int = 1,
    out_buffer_size: int = 4096,
    in_buffer_size: int = 4096
)
```

**Methods:**
- `connect() -> _ConnectedPipe` – blocks until a client connects. Returns a context manager that yields a `PipeHandle`. The handle is automatically invalidated when the context exits.
- `disconnect() -> None` – disconnects the current client (idempotent). Does not close the pipe.
- `close() -> None` – closes the pipe handle. If a client is connected, it is disconnected first. Errors during disconnect are propagated.
- All I/O methods (`read`, `write`, `peek`, etc.) are available **only after a client is connected**. They delegate to the underlying `PipeHandle`.

### 2. `ClientPipe` – connects to an existing named pipe

```python
from pylwp2_pipe import ClientPipe

with ClientPipe(name: str, access: Literal['r','w','rw'] = 'rw') as pipe:
    # pipe is a PipeHandle
```

**Important:** The client **always operates in byte mode** regardless of the server's mode. It does not provide a way to change the pipe mode.

**Methods:** The context manager yields a `PipeHandle` (see below). All I/O operations are performed through that handle.

### 3. `PipeHandle` – low-level I/O operations on a connected pipe

This class is never instantiated directly; it is returned by `ServerPipe.connect()` and `ClientPipe` context managers.

**Public methods:**

- **`read(size: int) -> bytes`** – reads up to `size` bytes. Returns the data read. Raises `PipeError` on failure.
- **`read_message(size: int) -> tuple[bytes, bool]`** – reads a message (message mode only). Returns `(data, incomplete)` where `incomplete` is `True` if the message was larger than `size` and more data remains.
- **`read_exactly(size: int) -> bytes`** – reads exactly `size` bytes, ignoring message boundaries. Loops until the buffer is full.
- **`write(data: bytes) -> int`** – writes data in a single attempt; returns the number of bytes written.
- **`write_all(data: bytes) -> None`** – writes all data, looping if necessary.
- **`peek() -> int`** – returns the number of bytes available in the pipe without reading.
- **`flush() -> None`** – flushes write buffers.
- **`invalidate() -> None`** – marks the handle as invalid (used internally).
- **`valid -> bool`** – property indicating whether the handle is still open.

### 4. `PipeError` – custom exception

- **`win32_error: int`** – Windows error code from `GetLastError()`.
- Exception message includes the error code and a human‑readable description.

## Usage Examples

### Server (echo, byte mode)

```python
from pylwp2_pipe import ServerPipe

with ServerPipe(r'\\.\pipe\echo', mode='rw') as server:
    with server.connect() as client:
        data = client.read(4096)
        if data:
            client.write_all(b'Echo: ' + data)
```

### Client (byte mode)

```python
from pylwp2_pipe import ClientPipe

with ClientPipe(r'\\.\pipe\echo', access='rw') as pipe:
    pipe.write_all(b'Hello')
    reply = pipe.read(4096)
```

## Important Notes

- **Windows only** – the library uses WinAPI functions and will not work on other platforms.
- **Synchronous / blocking** – all operations block until complete. No async support.
- **Resource management** – handles are automatically closed when objects are garbage‑collected (`__del__`). Context managers (`with`) are strongly recommended for deterministic cleanup.
- **Client pipe mode** – the client cannot change the pipe mode; it always uses byte mode. The server determines whether the pipe operates in byte or message mode.
- **Error handling** – any WinAPI failure raises `PipeError` with the corresponding error code.
- **Thread safety** – the library is **not thread‑safe**. Do not share a `PipeHandle` across threads without external synchronisation.

## Related Links

- Original Lua library: [lua-win-pipe-v2](https://github.com/dsabdrashitov/lua-win-pipe-v2)
- GitHub repository (this port): [pylwp2-pipe](https://github.com/yourusername/pylwp2-pipe) (update URL accordingly)
