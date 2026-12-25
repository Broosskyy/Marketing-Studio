"""Second safety net behind the allow list: private things never leave the PC. Absolute paths in texts are cut out and noted, everything else stops the item."""
import getpass
import os
import re
import subprocess

NAMES = re.compile(r'(^|/)(player(-prev)?\.log|\.env[^/]*|[^/]*\.(key|pem|pfx|p12|kdbx|sqlite|db)|id_(rsa|ed25519)[^/]*|credentials[^/]*|secrets?[^/]*|settings\.local\.json|schluessel[^/]*|einstellungen\.json|MEMORY\.md|SPEICHER\.md|[^/]*\.entwurf\.md)$', re.I)
SECRETS = [
    ('Schlüssel', re.compile(r'\b(sk|pk|rk)[-_](live|test|proj|ant)?[-_]?[A-Za-z0-9_\-]{16,}')),
    ('Schlüssel', re.compile(r'\b(ghp|gho|ghs|github_pat|glpat|xox[abp]|AKIA|sbp|sb_secret|vercel)_?[A-Za-z0-9_\-]{12,}')),
    ('Token', re.compile(r'\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}')),
    ('Token', re.compile(r'\bBearer\s+[A-Za-z0-9_\-.]{16,}')),
    ('privater Schlüssel', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),
    ('Zugangsdaten', re.compile(r'\b(password|passwort|passwd|secret|token|api[_-]?key|service_role[_a-z]*)\s*[:=]\s*["\']?[A-Za-z0-9_\-./+]{8,}', re.I)),
    ('E-Mail-Adresse', re.compile(r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}\b')),
    ('Netzadresse', re.compile(r'\b(192\.168|10\.\d{1,3}|172\.(1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b')),
]
# A drive with a folder behind it. Inside of quotes or code marks the path may hold spaces.
SEG = r'[^\\/:*?"<>|\s`\'()\[\],;]+'
DRIVE = r'(?<![A-Za-z0-9])[A-Za-z]:[\\/]{1,2}'
QUOTED = re.compile(r'(?<=[`"\'„])'+DRIVE+r'[^`"\'“\n]*(?=[`"\'“])')
OPEN = re.compile(DRIVE+r'(?:Program Files(?: \(x86\))?[\\/]+|Users[\\/]+)?(?:'+SEG+r'[\\/]*)*')
UNIX = re.compile(r'(?<![\w.~])/(?:[a-z]/|home/|Users/|mnt/)[^\s`"\')\]]+')
ENVIRONMENT = re.compile(r'%(USERPROFILE|APPDATA|LOCALAPPDATA)%[^\s`"\')\]]*')


class Refused(Exception):
    pass


def people():
    """Words that name the owner of this PC. Asked from the system, so that no name stands in the code. A family name alone is left out: many are ordinary words."""
    words = set()
    for ask in (getpass.getuser, lambda: os.path.basename(os.path.expanduser('~'))):
        try:
            words.add(ask())
        except (OSError, KeyError):
            pass
    for what in ('user.name', 'user.email'):
        try:
            got = subprocess.run(['git', 'config', what], capture_output=True, text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            got = ''
        if got:
            words.update((got, got.split()[0]) if what == 'user.name' else (got, got.split('@')[0]))
    return {w for w in words if len(w) >= 4 and w.lower() not in ('user', 'admin', 'info', 'mail')}


class Guard:
    def __init__(self, project_names=('project-nexus',), names=None):
        self.projects = project_names
        self.people = people() if names is None else set(names)
        self.words = re.compile(r'(?<![A-Za-zÄÖÜäöüß])('+'|'.join(map(re.escape, sorted(self.people, key=len, reverse=True)))+r')(?![A-Za-zÄÖÜäöüß])', re.I) if self.people else None
        self.notes = []

    def note(self, where, what):
        if (where, what) not in self.notes:
            self.notes.append((where, what))

    def name(self, relative):
        p = str(relative).replace('\\', '/')
        if NAMES.search(p):
            raise Refused(f'Dateiname gesperrt: {p.rsplit("/", 1)[-1]}')
        if self.words and self.words.search(p):
            raise Refused('Dateiname enthält einen Personennamen')

    def _path(self, m):
        p = re.sub(r'[\\/]+', '/', m.group(0))
        for name in self.projects:
            i = p.find('/'+name+'/')
            if i >= 0 and len(p) > i+len(name)+2:
                return p[i+len(name)+2:]
        return '[Pfad auf dem PC]'

    def text(self, text, where):
        """Cleaned text. Raises Refused when something private is in it that must not simply be cut out."""
        if not text:
            return text
        out = text
        for pattern in (QUOTED, OPEN, UNIX, ENVIRONMENT):
            out = pattern.sub(self._path, out)
        if out != text:
            self.note(where, 'Pfad des PCs entfernt')
        for what, pattern in SECRETS:
            if pattern.search(out):
                raise Refused(f'{what} im Text')
        if self.words and self.words.search(out):
            raise Refused('Personenname im Text')
        return out

    def tree(self, value, where):
        if isinstance(value, str):
            return self.text(value, where)
        if isinstance(value, dict):
            return {k: self.tree(v, where) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self.tree(v, where) for v in value]
        return value
