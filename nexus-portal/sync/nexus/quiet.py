"""Stays out of the way of the game: low priority, few processes, and a halt while somebody measures frame times alone on this PC."""
import ctypes
import os
import subprocess
import sys
import time

# The queue of the builds locks one byte in each of these files. Whoever measures alone holds all of them at once.
LANES = ['token0', 'token1', 'token2', 'token3', 'token4', 'unity', 'unity2', 'job']
BELOW_NORMAL = 0x4000


def modest():
    if sys.platform == 'win32':
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), BELOW_NORMAL)


def held(path):
    """True when another process has locked the first byte. Reading takes no lock itself, so nobody is disturbed."""
    try:
        f = os.open(path, os.O_RDONLY | getattr(os, 'O_BINARY', 0))
    except OSError:
        return False
    try:
        os.read(f, 1)
        return False
    except OSError:
        return True
    finally:
        os.close(f)


def measuring(folder):
    return bool(folder) and all(held(os.path.join(folder, n)) for n in LANES)


class Quiet:
    def __init__(self, folder, say=print):
        self.folder, self.say, self.told = folder, say, False

    def wait(self):
        """Returns once nobody measures."""
        while measuring(self.folder):
            if not self.told:
                self.say('Pause: Auf dem PC läuft gerade eine Messung, die allein sein will.')
                self.told = True
            time.sleep(3)
        self.told = False

    def run(self, command):
        """Runs a program below normal priority and holds it while somebody measures."""
        p = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=BELOW_NORMAL if sys.platform == 'win32' else 0)
        held_now = False
        while True:
            try:
                out, err = p.communicate(timeout=2)
                return p.returncode, out, err.decode('utf-8', 'replace')
            except subprocess.TimeoutExpired:
                now = measuring(self.folder)
                if now != held_now and sys.platform == 'win32':
                    call = ctypes.windll.ntdll.NtSuspendProcess if now else ctypes.windll.ntdll.NtResumeProcess
                    call(int(p._handle))
                    held_now = now


def rest(seconds, say):
    """Gives the last files of a test round the time that the tool asks for before it touches a file."""
    say(f'Warte {seconds} s, bis die letzten Dateien fertig geschrieben sind.')
    time.sleep(seconds)
