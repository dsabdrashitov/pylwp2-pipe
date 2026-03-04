import logging
import signal

from pylwp2_pipe import ServerPipe, PipeError
from pylwp2_pipe.winapi_constants import INVALID_HANDLE_VALUE
from pylwp2_pipe.winapi_kernel32 import kernel32

_logger = logging.getLogger(__name__)

PIPE_NAME = r'\\.\pipe\testpipe'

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

        _logger.info("before connect")
        with server.connect() as pipe:
            _logger.info("connected")

            _logger.info("write long y*600")
            pipe.write_all(b'y' * 600)

            _logger.info("sync read 1")
            _logger.info(f"received {pipe.read(1)}")

            _logger.info("peek")
            p = pipe.peek()
            _logger.info(f"peeked {p}")
            assert (p == 499)
            _logger.info(f"received {len(pipe.read_exactly(p))}")

            _logger.info("wait for client closing pipe")
            try:
                pipe.read(1)
                raise AssertionError("should raise exception before this line")
            except PipeError as e:
                if e.win32_error == 233 or e.win32_error == 109:
                    _logger.info("client closed pipe - ok")
                else:
                    raise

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
