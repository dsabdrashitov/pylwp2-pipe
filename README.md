# pylwp2-pipe

Python bindings for Windows Named Pipes — a direct port of the [lua-win-pipe-v2](https://github.com/dsabdrashitov/lua-win-pipe-v2) library.  
It provides a clean, synchronous interface to named pipes using only the Python standard library (`ctypes`).

## Features

- **Byte & Message Modes** – work with continuous data streams or atomic message packets.
- **Resource Safety** – pipes are automatically closed via `__del__` and can be used as context managers (`with` statement).
- **Comprehensive Error Handling** – Windows error codes are translated into detailed `PipeError` exceptions.
- **Zero Dependencies** – uses only `ctypes` and the Windows API.
- **Familiar API** – methods mirror the original Lua library for easy migration.

## Requirements

- Windows (any version supporting named pipes)
- Python 3.8 or higher

## Installation

```bash
pip install git+https://github.com/dsabdrashitov/pylwp2-pipe.git
```

## API Reference

### `ServerPipe`

```python
from pylwp2_pipe import ServerPipe

pipe = ServerPipe(
    name=r'\\.\pipe\mypipe',
    mode='rw',                # 'r', 'w', or 'rw'
    message_mode=False,        # True for message mode
    first_instance=True,       # ensure this is the first/only instance
    max_instances=1,           # 1–255 or PIPE_UNLIMITED_INSTANCES
    out_buffer_size=4096,
    in_buffer_size=4096
)
```

**Methods:**
- `connect() -> _ConnectedPipe` – waits for a client; returns a context manager that yields a `PipeHandle` and auto‑disconnects on exit.
- `disconnect()` – disconnects the current client (idempotent).
- `close()` – closes the server pipe (also called on garbage collection).
- All I/O methods (`read`, `write`, etc.) are available after a client connects (delegated to the active `PipeHandle`).

### `ClientPipe`

```python
from pylwp2_pipe import ClientPipe

with ClientPipe(r'\\.\pipe\mypipe', access='rw') as pipe:
    # pipe is a PipeHandle instance
    data = pipe.read(1024)
    pipe.write_all(b'response')
```

**Parameters:**
- `name` – pipe name (e.g., `r'\\.\pipe\name'`)
- `access` – `'r'` (read‑only), `'w'` (write‑only), or `'rw'` (read‑write)

**Note:** The client connects to an existing pipe and **always operates in byte mode**. It does not provide a way to change the pipe mode (message mode is determined by the server). This matches the behavior of the original Lua library.

**Methods:** same as `PipeHandle` (see below).

### `PipeHandle`

Encapsulates a connected pipe handle. Returned by `ServerPipe.connect()` and `ClientPipe` context managers.

- **`read(size: int) -> bytes`** – reads up to `size` bytes (byte mode).
- **`read_message(size: int) -> tuple[bytes, bool]`** – reads a message; returns `(data, incomplete)` where `incomplete` is `True` if the message was truncated.
- **`read_exactly(size: int) -> bytes`** – reads exactly `size` bytes, ignoring message boundaries.
- **`write(data: bytes) -> int`** – writes data in a single attempt; returns number of bytes written.
- **`write_all(data: bytes) -> None`** – writes all data, looping if necessary.
- **`peek() -> int`** – returns number of bytes available without reading.
- **`flush() -> None`** – flushes write buffers.
- **`invalidate()`** – marks the handle as invalid (used internally).
- **`valid -> bool`** – property indicating whether the handle is still open.

### `PipeError`

Exception raised on any Windows API failure.

- **`win32_error`** – integer error code from `GetLastError()`.
- Exception message includes the error code and a human‑readable description.

## Examples

### Server (echo)

```python
from pylwp2_pipe import ServerPipe

pipe_name = r'\\.\pipe\echo'

with ServerPipe(pipe_name, mode='rw') as server:
    print(f"Server '{pipe_name}' waiting for client...")
    with server.connect() as client:
        print("Client connected.")
        data = client.read(1024)
        print(f"Received: {data}")
        client.write_all(b'Echo: ' + data)
    # client automatically disconnected
# server automatically closed
```

### Client

```python
from pylwp2_pipe import ClientPipe

pipe_name = r'\\.\pipe\echo'

with ClientPipe(pipe_name, access='rw') as pipe:
    pipe.write_all(b'Hello, server!')
    response = pipe.read(1024)
    print(f"Server replied: {response}")
```

## Original Lua Library

This Python port is based on [lua-win-pipe-v2](https://github.com/dsabdrashitov/lua-win-pipe-v2) by dsabdrashitov.  
The API and behavior closely follow the Lua version to ease migration of existing code.

---
<!-- ai-assisted: true -->
> [!NOTE]
> This project is **AI-assisted**. The architecture and implementation were developed through a collaborative process between a human engineer and Artificial Intelligence to ensure high code quality and efficiency.
