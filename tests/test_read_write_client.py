import logging
import signal

from pylwp2_pipe import ClientPipe, PipeError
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
    _logger.info("before connect")
    with ClientPipe(PIPE_NAME) as pipe:
        global handle
        # noinspection PyProtectedMember
        handle = pipe._handle

        _logger.info("connected")

        _logger.info("write long x*5000")
        pipe.write_all(b'x' * 5000)

        _logger.info("read long y*5000")
        r = pipe.read(4500)
        _logger.info(f"received ({len(r)}){r[:5]}...")
        assert(r == (b'y' * 4500))
        r = pipe.read(1000)
        _logger.info(f"received ({len(r)}){r[:5]}...")
        assert (r == (b'y' * 500))

        _logger.info("ok")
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
