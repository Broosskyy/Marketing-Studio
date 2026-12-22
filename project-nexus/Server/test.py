"""Integration test of the online game: a real server process and separate client processes that talk over UDP on localhost.
Usage: python3 test.py <part>...   Parts: rules modes cut social cheat eco crash load16 load64, or: all
       python3 test.py unity [mode]   the game client in the simulation of Tools/sim against this server and a second client process
Every part starts its own server on its own port, so parts can run at the same time. Latency, jitter and loss are added inside the
clients in both directions. Exit code 0 means that everything passed. Build first with build.py, or give NEXUS_SERVER and NEXUS_CLIENT."""
import json
import os
import random
import signal
import subprocess
import sys
import tempfile
import threading
import time

import build

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('NEXUS_OUT', os.path.join(HERE, 'out'))
MODES = ['tdm', 'ffa', 'dom', 'gun', 'waves']
PORTS = {p: 28100+20*i for i, p in enumerate(['rules', 'modes', 'cut', 'social', 'cheat', 'eco', 'crash', 'load16', 'load64', 'unity'])}
problems = []


def program(name):
    own = os.environ.get('NEXUS_'+name.upper())
    return own.split() if own else [build.DOTNET, os.path.join(OUT, 'nexus-%s.dll' % name)]


def check(ok, text):
    print(('ok     ' if ok else 'WRONG  ')+text, flush=True)
    if not ok:
        problems.append(text)


class Server:
    def __init__(self, port, folder, *extra):
        self.port, self.folder, self.lines = port, folder, []
        self.args = program('server')+['--port', str(port), '--data', folder, '--local', '--fast-key', '--max-per-host', '100']+[str(e) for e in extra]
        self.start()

    def start(self):
        n = len(self.lines)
        self.p = subprocess.Popen(self.args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        threading.Thread(target=self.read, args=(self.p,), daemon=True).start()
        self.wait('ledger is balanced', 15, n)

    def read(self, p):
        for line in p.stdout:
            self.lines.append(line.rstrip())

    def wait(self, text, seconds, start=0):
        end = time.time()+seconds
        while time.time() < end:
            for line in self.lines[start:]:
                if text in line:
                    return line
            time.sleep(.02)
        raise SystemExit('server on port %d did not say "%s":\n%s' % (self.port, text, '\n'.join(self.lines[-15:])))

    def ask(self, command):
        n = len(self.lines)
        self.p.stdin.write(command+'\n')
        return self.wait('> ', 5, n)[2:]

    def kill(self):
        self.p.send_signal(signal.SIGKILL)
        self.p.wait()

    def quit(self):
        audit = self.ask('audit')
        check(audit == 'ledger is balanced', 'server on port %d: %s' % (self.port, audit))
        self.p.stdin.write('quit\n')
        check(self.p.wait(10) == 0, 'server closed cleanly')


class Client:
    def __init__(self, port, server=None, **options):
        self.lines, self.server = [], server
        args = program('client')+['--port', str(port)]
        for k, v in options.items():
            args += ['--'+k, str(v)]
        self.p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        self.t = threading.Thread(target=self.read, daemon=True)
        self.t.start()

    def read(self):
        for line in self.p.stdout:
            line = line.rstrip()
            self.lines.append(line)
            if self.server and line.startswith('grant '):
                self.server.ask(line)

    def said(self, text, seconds):
        end = time.time()+seconds
        while time.time() < end:
            for line in self.lines:
                if line.startswith(text):
                    return line[len(text):].strip()
            time.sleep(.02)
        raise SystemExit('client did not say "%s":\n%s' % (text, '\n'.join(self.lines)))

    def end(self, seconds):
        try:
            code = self.p.wait(seconds)
        except subprocess.TimeoutExpired:
            self.p.kill()
            code = -1
        self.t.join(2)
        result = {}
        for line in self.lines:
            if line.startswith('{'):
                result = json.loads(line)
        result['code'] = code
        return result


def folder(part):
    return tempfile.mkdtemp(prefix='nexus-%s-' % part)


def numbers(r):
    return 'ping %.0f ms, loss %.1f %%, %.0f kbit/s down, %.0f up, %.0f bytes per snapshot, prediction error mean %.4f m, p99 %.3f m, max %.2f m, %d hits of %d shots' % (
        r['rtt_ms'], r['loss']*100, r['kbit_in'], r['kbit_out'], r['snap_bytes'], r['error_mean'], r['error_p99'], r['error_max'], r['hits'], r['shots'])


def agree(server, mode, results, count):
    """The clients and the log of the server must tell the same story."""
    for i in range(count):
        told = {r['results'][i] if len(r['results']) > i else 'nothing' for r in results}
        check(len(told) == 1 and 'nothing' not in told, '%s: %d clients report the same result: %s' % (mode, len(results), sorted(told)[0][:150]))
        one = sorted(told)[0].split('|')
        if len(one) < 5:
            continue
        line = [x for x in server.lines if 'match %s ended' % one[0] in x]
        check(bool(line) and 'winner %s' % one[1] in line[0] and 'score %s,' % one[3] in line[0] and line[0].endswith('result '+one[4]), '%s: server says the same as the clients' % mode)


# ---- parts
def rules():
    c = Client(0, scenario='rules')
    r = c.end(60)
    for line in c.lines:
        print('       '+line)
    check(r['code'] == 0, 'every mode ends by its own rules')


def mode_part(mode, port, matches=1):
    s = Server(port, folder(mode), '--time', 20, '--lobby', 2, '--countdown', 2, '--result', 3)
    a = Client(port, name='Ann', mode=mode, matches=matches, lag=80, jitter=20, loss=2, seed=5)
    b = Client(port, name='Bob', mode=mode, matches=matches, lag=40, jitter=10, loss=1, seed=6)
    r = [a.end(110), b.end(110)]
    check(all(x['code'] == 0 for x in r), '%s: both clients went from the lobby through the match and back' % mode)
    if all('rtt_ms' in x for x in r):
        agree(s, mode, r, matches)
        for x in r:
            print('       %s %s' % (mode, numbers(x)))
            check(x['error_p99'] < .1 and x['error_mean'] < .02, '%s: prediction error is small' % mode)
        check(sum(x['payout'] for x in r) > 0, '%s: reward was paid' % mode)
    s.quit()


def modes():
    # Five servers with two clients each, at the same time.
    t = [threading.Thread(target=mode_part, args=(m, PORTS['modes']+i)) for i, m in enumerate(MODES)]
    for x in t:
        x.start()
    for x in t:
        x.join()


def cut():
    port = PORTS['cut']
    s = Server(port, folder('cut'), '--time', 25, '--lobby', 2, '--countdown', 2, '--result', 3)
    a = Client(port, name='Ann', mode='tdm', create='yes', people=2, rules='tactical', lag=60, jitter=10, loss=1, cut=6)
    b = Client(port, name='Bob', join=a.said('room', 15), lag=60, jitter=10, loss=1, seed=2)
    ra, rb = a.end(70), b.end(70)
    check(ra['code'] == 0 and rb['code'] == 0, 'private room: both played to the end')
    check(ra.get('reconnects') == 1, 'cut connection came back into the running match')
    agree(s, 'reconnect', [ra, rb], 1)
    print('       '+numbers(ra))
    s.quit()


def scenario(name, seconds, *extra, **options):
    port = PORTS[name]
    s = Server(port, folder(name), *extra)
    c = Client(port, server=s, scenario=name, **options)
    r = c.end(seconds)
    for line in c.lines:
        if not line.startswith(('{', 'grant')):
            print('       '+line)
    check(r['code'] == 0, name+' scenario')
    return s


def social():
    s = scenario('social', 60, '--lobby', 2, '--countdown', 2)
    reports = open(os.path.join(s.folder, 'ledger/reports.log')).read()
    check('spam' in reports, 'report is stored with the latest messages')
    s.quit()


def cheat():
    s = scenario('cheat', 90, '--time', 80, '--countdown', 2)
    print('       '+s.ask('status'))
    log = open(os.path.join(s.folder, 'ledger/anomalies.log')).read()
    check('speed' in log and 'unknown message' in log, 'attempts are in the anomaly log')
    s.quit()


def eco():
    s = scenario('eco', 90)
    s.quit()


def crash():
    port, kills, seed = PORTS['crash'], 3, int(time.time())
    random.seed(seed)
    s = Server(port, folder('crash'))
    c = Client(port, scenario='crash', pairs=6, seconds=36, lag=120, jitter=30, loss=2)
    c.said('trading', 30)
    for i in range(kills):
        time.sleep(random.uniform(1.5, 3.5))
        s.kill()
        n = len(s.lines)
        time.sleep(.3)
        s.start()
        boot = [x for x in s.lines[n:] if 'ledger' in x]
        check(boot and 'WARNING' not in ' '.join(boot), 'kill -9 number %d: %s' % (i+1, boot[-1] if boot else 'no answer'))
        s.wait('is here', 20, n)
        time.sleep(2)
    r = c.end(90)
    for line in c.lines[-12:]:
        print('       '+line)
    check(r['code'] == 0 and r['reconnects'] >= kills, 'random seed %d: %s trades over %d crashes, nothing confirmed was lost, nothing happened twice, %s requests were already done when the client asked again' % (seed, r.get('trades'), kills, r.get('again')))
    print('       '+s.ask('status'))
    s.quit()


def load(count):
    name = 'load%d' % count
    port = PORTS[name]
    s = Server(port, folder(name), '--lobby', 3, '--countdown', 1, '--time', 120, '--score', 1000)
    # Two processes, so that the clients do not slow each other down too much.
    c = [Client(port, scenario='load', count=count//2, seconds=25, mode=m, seed=i) for i, m in enumerate(['tdm,dom', 'ffa,tdm'])]
    c[0].said('measuring', 40)
    c[1].said('measuring', 40)
    cpu = ticks(s.p.pid)
    time.sleep(20)
    used = (ticks(s.p.pid)-cpu)/20
    print('       '+s.ask('status'))
    r = [x.end(60) for x in c]
    for x in r:
        print('       '+json.dumps(x))
    check(all(x['code'] == 0 and x['playing'] == count//2 for x in r), '%d clients stayed in their matches' % count)
    print('       server used %.1f %% of one core with %d clients' % (used*100, count))
    s.quit()


def unity(mode='tdm'):
    """Three processes: server, headless client, and the Unity client code inside the simulation. This is not a run of Unity itself."""
    sim = os.path.join(HERE, '../Tools/sim/build.py')
    out = os.environ.setdefault('SIM_OUT', '/tmp/nexus-sim-net')
    if subprocess.run([sys.executable, sim, 'build']).returncode:
        check(False, 'the simulation compiles')
        return
    port = PORTS['unity']
    s = Server(port, folder('unity'), '--time', 25, '--lobby', 5, '--countdown', 2, '--result', 4)
    log = os.path.join(out, 'online_separate.txt')
    with open(log, 'w') as f:
        game = subprocess.Popen([sys.executable, sim, '200', 'online', '-nexus-server', '127.0.0.1:%d' % port, '-nexus-mode', mode], stdout=f, stderr=subprocess.STDOUT)
    end = time.time()+60
    while 'lets this client in' not in open(log).read() and time.time() < end and game.poll() is None:
        time.sleep(.05)
    b = Client(port, name='Bob', mode=mode, matches=1, lag=40, jitter=10, loss=1, seed=6)
    r = b.end(120)
    code = game.wait(120)
    text = open(log).read()
    passed = [x for x in text.splitlines() if x.startswith(('PASS', 'FAIL'))]
    for x in passed:
        print('       '+x)
    check(code == 0 and passed and all(x.startswith('PASS') for x in passed), 'every step of the game client passed')
    told = [x.split('RESULT ', 1)[1].strip() for x in text.splitlines() if 'RESULT ' in x]
    match, winner, how, score, table = (r.get('results') or ['||||'])[0].split('|')
    check(bool(told) and told[0] == '%s %s %s' % (match, score, table), 'game client and headless client report the same result: %s' % told)
    check(any('match %s ended' % match in x and x.endswith('result '+table) for x in s.lines), 'the server says the same')
    s.quit()


def ticks(pid):
    try:
        f = open('/proc/%d/stat' % pid).read().rsplit(')', 1)[1].split()
        return (int(f[11])+int(f[12]))/os.sysconf('SC_CLK_TCK')
    except OSError:
        return 0


PARTS = {'rules': rules, 'modes': modes, 'cut': cut, 'social': social, 'cheat': cheat, 'eco': eco, 'crash': crash, 'load16': lambda: load(16), 'load64': lambda: load(64), 'unity': unity}


def main():
    wanted = sys.argv[1:] or ['all']
    if wanted[0] == 'unity' and len(wanted) == 2 and wanted[1] in MODES:
        mode = wanted[1]
        PARTS['unity '+mode] = lambda: unity(mode)
        wanted = ['unity '+mode]
    if wanted == ['all']:
        wanted = [p for p in PARTS if p != 'unity']
    if any(p not in PARTS for p in wanted):
        print(__doc__)
        return 2
    if not os.environ.get('NEXUS_SERVER'):
        if not os.path.exists(os.path.join(OUT, 'nexus-client.dll')):
            build.main(OUT)
    for p in wanted:
        t = time.time()
        print('--- '+p, flush=True)
        PARTS[p]()
        print('--- %s took %.0f s' % (p, time.time()-t), flush=True)
    print('PASSED' if not problems else 'FAILED: '+'; '.join(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
