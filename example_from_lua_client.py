"""
Simple echo client using pylwp2-pipe.
Connects to the echo server, sends a message, and prints the reply.
"""

from pylwp2_pipe import ClientPipe, PipeError

PIPE_NAME = r'\\.\pipe\MyTestPipe'

def main():
    print(f"[Client] Connecting to pipe: {PIPE_NAME}")
    try:
        with ClientPipe(PIPE_NAME, access='rw') as pipe:
            print("[Client] Connected. Sending message...")

            # 1. Send a message to the server
            print("[Client] Writing message...")
            done = pipe.write(b"This is a long message to test message mode")
            print(f"[Client] Wrote {done} bytes")

            # 2. Read the server's response (blocking)
            print("[Client] Waiting for server response...")
            resp = pipe.read(1024)  # read up to 1024 bytes
            print(f"[Client] Server said: {resp}")

            # 3. Send an exact number of bytes using write_all
            print("[Client] Sending 10 bytes exactly...")
            pipe.write_all(b"1234567890EXTRA")  # server will read only first 10

        print("[Client] Done.")
    except Exception as e:
        print(f"[Client] Error: {e}")
        raise


if __name__ == "__main__":
    main()
