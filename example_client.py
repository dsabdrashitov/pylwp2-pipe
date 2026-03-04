"""
Simple echo client using pylwp2-pipe.
Connects to the echo server, sends a message, and prints the reply.
"""

from pylwp2_pipe import ClientPipe

PIPE_NAME = r'\\.\pipe\echoserver'
MESSAGE = b"Hello, named pipe!"


def main():
    print(f"[Client] Connecting to pipe: {PIPE_NAME}")
    try:
        with ClientPipe(PIPE_NAME, access='rw') as pipe:
            print("[Client] Connected. Sending message...")
            pipe.write_all(MESSAGE)
            print(f"[Client] Sent {len(MESSAGE)} bytes: {MESSAGE!r}")

            # Read reply (assuming server echoes back)
            reply = pipe.read(4096)
            print(f"[Client] Received {len(reply)} bytes: {reply!r}")

            if reply == b"Echo: " + MESSAGE:
                print("[Client] Echo verified successfully.")
            else:
                print("[Client] Warning: reply does not match sent message.")
    except Exception as e:
        print(f"[Client] Error: {e}")
        raise


if __name__ == "__main__":
    main()
