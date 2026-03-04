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

            _logger.info("read long x*5000")
            r = pipe.read(4500)
            _logger.info(f"received ({len(r)}){r[:5]}...")
            assert (r == (b'x' * 4500))
            r = pipe.read(1000)
            _logger.info(f"received ({len(r)}){r[:5]}...")
            assert (r == (b'x' * 500))

            _logger.info("write long y*5000")
            pipe.write_all(b'y' * 5000)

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
