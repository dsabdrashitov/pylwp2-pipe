"""
Simple echo server using pylwp2-pipe.
Waits for a client connection, reads data, and sends it back.
"""

from pylwp2_pipe import ServerPipe

PIPE_NAME = r'\\.\pipe\echoserver'


def main():
    print(f"[Server] Creating pipe: {PIPE_NAME}")
    with ServerPipe(PIPE_NAME, mode='rw', message_mode=False) as server:
        print("[Server] Waiting for client to connect...")
        # `server.connect()` returns a context manager that yields a PipeHandle
        # and automatically disconnects when the block exits.
        with server.connect() as client:
            print("[Server] Client connected.")

            # Read data from client (up to 4096 bytes)
            data = client.read(4096)
            print(f"[Server] Received {len(data)} bytes: {data!r}")

            if data:
                # Echo back
                response = b"Echo: " + data
                client.write_all(response)
                print(f"[Server] Sent {len(response)} bytes: {response!r}")
            else:
                print("[Server] No data received.")

        # Client automatically disconnected here
        print("[Server] Client disconnected.")

    # Server automatically closed here
    print("[Server] Pipe closed.")


if __name__ == "__main__":
    main()
