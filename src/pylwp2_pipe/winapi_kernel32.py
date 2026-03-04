# winapi_kernel32.py
import ctypes
from ctypes import wintypes

kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)

# ----------------------------------------------------------------------
# HANDLE is an alias for wintypes.HANDLE (which is c_void_p)
# We'll define function prototypes explicitly to ensure correct parameter types.

# CreateFileW
# HANDLE CreateFileW(
#   LPCWSTR lpFileName,
#   DWORD dwDesiredAccess,
#   DWORD dwShareMode,
#   LPSECURITY_ATTRIBUTES lpSecurityAttributes,
#   DWORD dwCreationDisposition,
#   DWORD dwFlagsAndAttributes,
#   HANDLE hTemplateFile
# );
kernel32.CreateFileW.argtypes = [
    wintypes.LPCWSTR,  # lpFileName
    wintypes.DWORD,    # dwDesiredAccess
    wintypes.DWORD,    # dwShareMode
    wintypes.LPVOID,   # lpSecurityAttributes (LPSECURITY_ATTRIBUTES*)
    wintypes.DWORD,    # dwCreationDisposition
    wintypes.DWORD,    # dwFlagsAndAttributes
    wintypes.HANDLE,   # hTemplateFile
]
kernel32.CreateFileW.restype = wintypes.HANDLE

# CreateNamedPipeW
# HANDLE CreateNamedPipeW(
#   LPCWSTR lpName,
#   DWORD dwOpenMode,
#   DWORD dwPipeMode,
#   DWORD nMaxInstances,
#   DWORD nOutBufferSize,
#   DWORD nInBufferSize,
#   DWORD nDefaultTimeOut,
#   LPSECURITY_ATTRIBUTES lpSecurityAttributes
# );
kernel32.CreateNamedPipeW.argtypes = [
    wintypes.LPCWSTR,  # lpName
    wintypes.DWORD,    # dwOpenMode
    wintypes.DWORD,    # dwPipeMode
    wintypes.DWORD,    # nMaxInstances
    wintypes.DWORD,    # nOutBufferSize
    wintypes.DWORD,    # nInBufferSize
    wintypes.DWORD,    # nDefaultTimeOut
    wintypes.LPVOID,   # lpSecurityAttributes (LPSECURITY_ATTRIBUTES*)
]
kernel32.CreateNamedPipeW.restype = wintypes.HANDLE

# ConnectNamedPipe
# BOOL ConnectNamedPipe(
#   HANDLE hNamedPipe,
#   LPOVERLAPPED lpOverlapped
# );
kernel32.ConnectNamedPipe.argtypes = [
    wintypes.HANDLE,   # hNamedPipe
    wintypes.LPVOID,   # lpOverlapped (LPOVERLAPPED)
]
kernel32.ConnectNamedPipe.restype = wintypes.BOOL

# DisconnectNamedPipe
# BOOL DisconnectNamedPipe(
#   HANDLE hNamedPipe
# );
kernel32.DisconnectNamedPipe.argtypes = [
    wintypes.HANDLE,   # hNamedPipe
]
kernel32.DisconnectNamedPipe.restype = wintypes.BOOL

# CloseHandle
# BOOL CloseHandle(
#   HANDLE hObject
# );
kernel32.CloseHandle.argtypes = [
    wintypes.HANDLE,   # hObject
]
kernel32.CloseHandle.restype = wintypes.BOOL

# ReadFile
# BOOL ReadFile(
#   HANDLE hFile,
#   LPVOID lpBuffer,
#   DWORD nNumberOfBytesToRead,
#   LPDWORD lpNumberOfBytesRead,
#   LPOVERLAPPED lpOverlapped
# );
kernel32.ReadFile.argtypes = [
    wintypes.HANDLE,   # hFile
    wintypes.LPVOID,   # lpBuffer
    wintypes.DWORD,    # nNumberOfBytesToRead
    wintypes.LPDWORD,  # lpNumberOfBytesRead
    wintypes.LPVOID,   # lpOverlapped (LPOVERLAPPED)
]
kernel32.ReadFile.restype = wintypes.BOOL

# WriteFile
# BOOL WriteFile(
#   HANDLE hFile,
#   LPCVOID lpBuffer,
#   DWORD nNumberOfBytesToWrite,
#   LPDWORD lpNumberOfBytesWritten,
#   LPOVERLAPPED lpOverlapped
# );
kernel32.WriteFile.argtypes = [
    wintypes.HANDLE,   # hFile
    wintypes.LPCVOID,  # lpBuffer
    wintypes.DWORD,    # nNumberOfBytesToWrite
    wintypes.LPDWORD,  # lpNumberOfBytesWritten
    wintypes.LPVOID,   # lpOverlapped (LPOVERLAPPED)
]
kernel32.WriteFile.restype = wintypes.BOOL

# PeekNamedPipe
# BOOL PeekNamedPipe(
#   HANDLE hNamedPipe,
#   LPVOID lpBuffer,
#   DWORD nBufferSize,
#   LPDWORD lpBytesRead,
#   LPDWORD lpTotalBytesAvail,
#   LPDWORD lpBytesLeftThisMessage
# );
kernel32.PeekNamedPipe.argtypes = [
    wintypes.HANDLE,   # hNamedPipe
    wintypes.LPVOID,   # lpBuffer (can be None)
    wintypes.DWORD,    # nBufferSize
    wintypes.LPVOID,   # lpBytesRead
    wintypes.LPDWORD,  # lpTotalBytesAvail
    wintypes.LPVOID,   # lpBytesLeftThisMessage
]
kernel32.PeekNamedPipe.restype = wintypes.BOOL

# FlushFileBuffers
# BOOL FlushFileBuffers(
#   HANDLE hFile
# );
kernel32.FlushFileBuffers.argtypes = [
    wintypes.HANDLE,   # hFile
]
kernel32.FlushFileBuffers.restype = wintypes.BOOL

# FormatMessageW
# DWORD FormatMessageW(
#   DWORD dwFlags,
#   LPCVOID lpSource,
#   DWORD dwMessageId,
#   DWORD dwLanguageId,
#   LPWSTR lpBuffer,
#   DWORD nSize,
#   va_list *Arguments
# );
kernel32.FormatMessageW.argtypes = [
    wintypes.DWORD,    # dwFlags
    wintypes.LPCVOID,  # lpSource
    wintypes.DWORD,    # dwMessageId
    wintypes.DWORD,    # dwLanguageId
    wintypes.LPVOID,   # lpBuffer (LPWSTR)
    wintypes.DWORD,    # nSize
    wintypes.LPVOID,   # Arguments (va_list*)
]
kernel32.FormatMessageW.restype = wintypes.DWORD

# LocalFree
# HLOCAL LocalFree(
#   HLOCAL hMem
# );
kernel32.LocalFree.argtypes = [
    wintypes.HLOCAL,   # hMem
]
kernel32.LocalFree.restype = wintypes.HLOCAL
