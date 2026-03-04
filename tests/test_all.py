import os
import signal
import subprocess
import sys
import time


def run_tests(server_script, client_script):
    """
    Runs the server and client as subprocesses.
    When Ctrl+C (KeyboardInterrupt) is pressed, both processes are terminated.
    """
    server_proc = None
    client_proc = None
    try:
        # Start the server
        server_proc = subprocess.Popen(
            [sys.executable, server_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        print(f"Server {server_script} started (PID: {server_proc.pid})")

        # Give the server some time to initialize
        time.sleep(0.5)

        # Start the client
        client_proc = subprocess.Popen(
            [sys.executable, client_script],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        print(f"Client {client_script} started (PID: {client_proc.pid})")

        # Wait for either process to finish (usually the client finishes first)
        while True:
            # Check process status with timeout to allow handling Ctrl+C
            server_ret = server_proc.poll()
            client_ret = client_proc.poll()

            if server_ret is not None:
                print(f"Server exited with code {server_ret}")
                # If server exited, terminate the client
                if client_proc.poll() is None:
                    os.kill(client_proc.pid, signal.CTRL_C_EVENT)
                break

            if client_ret is not None:
                print(f"Client exited with code {client_ret}")
                # If client exited, terminate the server
                if server_proc.poll() is None:
                    os.kill(server_proc.pid, signal.CTRL_C_EVENT)
                break

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nReceived Ctrl+C, terminating processes...")
        if server_proc:
            os.kill(server_proc.pid, signal.CTRL_C_EVENT)
            server_proc.wait(timeout=2)
        if client_proc:
            os.kill(client_proc.pid, signal.CTRL_C_EVENT)
            client_proc.wait(timeout=2)
    finally:
        # If processes are still alive, forcefully terminate
        for proc in (server_proc, client_proc):
            if proc and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    proc.kill()

    # Print process output for diagnostics
    print("=== Server errors ===")
    print(server_proc.stderr.read())
    print("=== Client errors ===")
    print(client_proc.stderr.read())

    print("\n=== Server output ===")
    print(server_proc.stdout.read())
    print("\n=== Client output ===")
    print(client_proc.stdout.read())

    if server_proc.returncode == 0 and client_proc.returncode == 0:
        print("✅ Tests passed successfully")
    else:
        print(f"❌ Tests failed: server={server_proc.returncode}, client={client_proc.returncode}")
        raise AssertionError(f"Test ({server_script}, {client_script}) failed.")


if __name__ == "__main__":
    run_tests("tests\\test_server_close_server.py", "tests\\test_server_close_client.py")
    run_tests("tests\\test_read_write_server.py", "tests\\test_read_write_client.py")
    run_tests("tests\\test_peek_server.py", "tests\\test_peek_client.py")
    run_tests("tests\\test_sequential_server.py", "tests\\test_sequential_client.py")
    run_tests("tests\\test_server_close_server.py", "tests\\test_server_close_client.py")

    print("✅✅✅ ALL tests passed successfully")
