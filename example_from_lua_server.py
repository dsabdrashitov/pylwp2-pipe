"""
Simple echo server using pylwp2-pipe.
Waits for a client connection, reads data, and sends it back.
"""

from pylwp2_pipe import ServerPipe

PIPE_NAME = r'\\.\pipe\MyTestPipe'


def main():
    print(f"[Server] Creating pipe: {PIPE_NAME}")
    with ServerPipe(PIPE_NAME, mode='rw', message_mode=True, first_instance=True) as server:
        print("[Server] Waiting for client to connect...")
        # `server.connect()` returns a context manager that yields a PipeHandle
        # and automatically disconnects when the block exits.
        with server.connect() as pipe:
            print("[Server] Client connected.")

            # 1. Test Peek and partial Read
            print("[Server] Waiting for data...")
            while True:
                avail = pipe.peek()
                if avail > 0:
                    break
                # In a real application you might add a small sleep here,
                # but for this sample it's acceptable to spin.

            data, incomplete = pipe.read_message(5)  # read only first 5 bytes
            print(f"[Server] Read partial: '{data}', more_data: {incomplete}")
            if incomplete:
                rest, incomplete = pipe.read_message(1024)
                print(f"[Server] Read rest: {rest}")


            # 2. Test Write and Flush
            print("[Server] Sending response...")
            done = pipe.write(b"Hello from Server!")
            print(f"[Server] Wrote {done} bytes")

            pipe.flush()
            # 3. Test Read Exactly
            print("[Server] Waiting for exact chunk (10 bytes)...")
            chunk = pipe.read_exactly(10)
            print(f"[Server] Received exact chunk: {chunk}")

        # Client automatically disconnected here
        print("[Server] Client disconnected.")

    # Server automatically closed here
    print("[Server] Pipe closed.")


if __name__ == "__main__":
    main()
