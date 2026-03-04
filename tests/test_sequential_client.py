import logging
import signal

from pylwp2_pipe import ClientPipe, PipeError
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
    for i in range(TESTS):
        _logger.info(f"before connect number {i}")
        with ClientPipe(PIPE_NAME) as pipe:
            global handle
            # noinspection PyProtectedMember
            handle = pipe._handle

            _logger.info("connected")

            _logger.info("write long z*4096")
            done = pipe.write(b'z' * 4096)
            _logger.info(f"done {done}")
            assert done == 4096

            s = bytes("hello, world!", "latin-1")
            _logger.info(f"write {s}")
            pipe.write_all(s)
            _logger.info(f"done")

            _logger.info("wait for server closing pipe")
            try:
                pipe.read(1)
                raise AssertionError("should raise exception before this line")
            except PipeError as e:
                if e.win32_error == 233 or e.win32_error == 109:
                    _logger.info("server closed pipe - ok")
                else:
                    raise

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
