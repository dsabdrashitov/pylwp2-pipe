import logging
import signal

from pylwp2_pipe import ServerPipe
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
            _logger.info(f"received: {pipe.read(1)}")
            _logger.info("read")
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
