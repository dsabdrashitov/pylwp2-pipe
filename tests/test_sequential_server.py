import logging
import signal

from pylwp2_pipe import ServerPipe, PipeError
from pylwp2_pipe.winapi_constants import INVALID_HANDLE_VALUE
from pylwp2_pipe.winapi_kernel32 import kernel32

_logger = logging.getLogger(__name__)

PIPE_NAME = r'\\.\pipe\testpipe'
TESTS = 3

handle = INVALID_HANDLE_VALUE
def signal_handler(signum, frame):
    _logger.info("Received signal")
    global handle
    if handle != INVALID_HANDLE_VALUE:
        kernel32.CloseHandle(handle)
signal.signal(signal.SIGINT, signal_handler)

def main():
    _logger.info("before create")
    server: ServerPipe
    with ServerPipe(PIPE_NAME) as server:
        global handle
        # noinspection PyProtectedMember
        handle = server._handle

        for i in range(TESTS):
            _logger.info(f"before connect number {i}")
            with server.connect() as pipe:
                _logger.info("connected")

                expected_len = 4096 + len("hello, world!")
                _logger.info("read 4096 + hello, world")
                r = pipe.read_exactly(expected_len)
                _logger.info(f"received {len(r)}")
                assert len(r) == expected_len

                _logger.info("ok")
            _logger.info("disconnected")
    _logger.info("closed")
    print("-" * 60)
    print("OK")

if __name__ == '__main__':
    logging.basicConfig(
        level=logging.DEBUG,
        format='{asctime} - {name} - {levelname} - {message}',
        style='{',
    )
    main()
