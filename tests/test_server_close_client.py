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
        try:
            pipe.write_all(b'x'*5000)
            raise AssertionError("should raise exception before this line")
        except PipeError as e:
            assert e.win32_error == 233
            _logger.info("received error - ok")
        _logger.info("write finished")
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
