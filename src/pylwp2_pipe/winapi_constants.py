from ctypes import wintypes

# -------------------------------------------------------------------------
# Generic access rights
# -------------------------------------------------------------------------
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000

# -------------------------------------------------------------------------
# Creation disposition
# -------------------------------------------------------------------------
OPEN_EXISTING = 3

# -------------------------------------------------------------------------
# Share mode (0 for exclusive access)
# -------------------------------------------------------------------------
NO_SHARE = 0

# -------------------------------------------------------------------------
# Flags and attributes (0 for synchronous I/O)
# -------------------------------------------------------------------------
SYNCHRONOUS = 0

# -------------------------------------------------------------------------
# Handle values
# -------------------------------------------------------------------------
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value

# -------------------------------------------------------------------------
# Windows error codes (from PipeError)
# -------------------------------------------------------------------------
ERROR_INVALID_HANDLE = 6
ERROR_PIPE_BUSY = 231
ERROR_PIPE_CONNECTED = 535
ERROR_BROKEN_PIPE = 109
ERROR_MORE_DATA = 234
ERROR_PIPE_NOT_CONNECTED = 233
ERROR_NO_DATA = 232
ERROR_FILE_NOT_FOUND = 2
ERROR_ACCESS_DENIED = 5

# -------------------------------------------------------------------------
# FormatMessage flags (from pipe_error.py)
# -------------------------------------------------------------------------
FORMAT_MESSAGE_ALLOCATE_BUFFER = 0x00000100
FORMAT_MESSAGE_FROM_SYSTEM = 0x00001000
FORMAT_MESSAGE_IGNORE_INSERTS = 0x00000200

# -------------------------------------------------------------------------
# Named pipe specific constants (from winbase.h)
# -------------------------------------------------------------------------
# Pipe access modes (for CreateNamedPipe)
PIPE_ACCESS_INBOUND = 0x00000001
PIPE_ACCESS_OUTBOUND = 0x00000002
PIPE_ACCESS_DUPLEX = 0x00000003

# Pipe type and read modes
PIPE_TYPE_BYTE = 0x00000000
PIPE_TYPE_MESSAGE = 0x00000004
PIPE_READMODE_BYTE = 0x00000000
PIPE_READMODE_MESSAGE = 0x00000002

# Pipe wait modes (always PIPE_WAIT for blocking I/O)
PIPE_WAIT = 0x00000000
PIPE_NOWAIT = 0x00000001

# Pipe remote client modes
PIPE_ACCEPT_REMOTE_CLIENTS = 0x00000000
PIPE_REJECT_REMOTE_CLIENTS = 0x00000008

# File flags for CreateNamedPipe
FILE_FLAG_FIRST_PIPE_INSTANCE = 0x00080000

# Special value for unlimited pipe instances
PIPE_UNLIMITED_INSTANCES = 255

# Default buffer size (common value, actual default varies by Windows version)
DEFAULT_PIPE_BUFFER_SIZE = 4096

# Timeout values
NMPWAIT_USE_DEFAULT_WAIT = 0x00000000
NMPWAIT_NOWAIT = 0x00000001
NMPWAIT_WAIT_FOREVER = 0xFFFFFFFF
