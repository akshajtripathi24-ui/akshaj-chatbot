"""Limits for code the AI runs on Windows. Linux has "resource limits" for this; Windows has "job objects".

A job here can't use more than its memory, can't use more than its processor time, can't start other programs, and is
ended when the job is closed."""
import ctypes
from ctypes import wintypes as w

k = ctypes.WinDLL("kernel32", use_last_error=True)


class Basic(ctypes.Structure):
    _fields_ = [("ProcessTime", ctypes.c_int64), ("JobTime", ctypes.c_int64), ("Flags", w.DWORD), ("MinSet", ctypes.c_size_t),
                ("MaxSet", ctypes.c_size_t), ("Active", w.DWORD), ("Affinity", ctypes.c_size_t), ("Priority", w.DWORD), ("Scheduling", w.DWORD)]


class Extended(ctypes.Structure):
    _fields_ = [("Basic", Basic), ("Io", ctypes.c_uint64 * 6), ("ProcessMemory", ctypes.c_size_t), ("JobMemory", ctypes.c_size_t),
                ("PeakProcess", ctypes.c_size_t), ("PeakJob", ctypes.c_size_t)]


k.CreateJobObjectW.restype = w.HANDLE
k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
k.CloseHandle.argtypes = [w.HANDLE]
PROCESS_TIME, ACTIVE, PROCESS_MEMORY, KILL_ON_CLOSE = 0x2, 0x8, 0x100, 0x2000
CREATE_SUSPENDED = 0x4
ntdll = ctypes.WinDLL("ntdll")
ntdll.NtResumeProcess.argtypes = [w.HANDLE]


def limit(process, memory, seconds, programs=1):
    """Puts a program that was started suspended in a job with these limits, then lets it run. Returns the job."""
    job = k.CreateJobObjectW(None, None)
    x = Extended()
    x.Basic.Flags = PROCESS_TIME | ACTIVE | PROCESS_MEMORY | KILL_ON_CLOSE
    x.Basic.ProcessTime, x.Basic.Active, x.ProcessMemory = int(seconds * 10_000_000), programs, memory
    handle = int(process._handle)
    ok = job and k.SetInformationJobObject(job, 9, ctypes.byref(x), ctypes.sizeof(x)) and k.AssignProcessToJobObject(job, handle)
    if not ok:                                   # never run it without its limits
        error = ctypes.get_last_error()
        process.kill()
        raise OSError("Windows wouldn't limit the program (error %d), so it wasn't run." % error)
    ntdll.NtResumeProcess(handle)
    return job


ntdll.NtSuspendProcess.argtypes = [w.HANDLE]


def pause(process, yes):
    (ntdll.NtSuspendProcess if yes else ntdll.NtResumeProcess)(int(process._handle))


def close(job):
    k.CloseHandle(job)
