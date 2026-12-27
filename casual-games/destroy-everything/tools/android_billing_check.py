#!/usr/bin/env python3
"""Runs the online APK with the Google Play plugin on an emulator, against the real server on this computer.

    python3 tools/android_billing_check.py game.apk [picture folder]

Shows what only Android can show: the app with Google's library starts, the plugin is found, Google's service
is asked after signing in, its answer reaches the game, and the game goes on. The emulator has no Google account,
so nothing can be bought here. Needs a debug APK (the session is put in with "run-as")."""
import json, os, re, subprocess, sys, tempfile, time, urllib.request

APP = "com.broosskyy.destroyeverything"
PORT = 8792
HERE = os.path.dirname(os.path.abspath(__file__))
apk, folder = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "billing-pictures"
os.makedirs(folder, exist_ok=True)
bad = 0


def adb(*command, limit=120):
    done = subprocess.run(["adb", *command], capture_output=True, timeout=limit)
    return (done.stdout + done.stderr).decode("utf-8", "replace")


def shell(command): return adb("shell", command)


def check(ok, text):
    global bad
    print(("PASS: " if ok else "FAIL: ") + text, flush=True)
    bad += not ok


def wait(test, seconds):
    end = time.time() + seconds
    while time.time() < end:
        found = test()
        if found: return found
        time.sleep(1)
    return None


def picture(name):
    with open(os.path.join(folder, name + ".png"), "wb") as f:
        f.write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True, timeout=60).stdout)


def ask(path, body=None):
    request = urllib.request.Request("http://127.0.0.1:%d%s" % (PORT, path), None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=5) as answer: return json.load(answer)


def answers():
    try: return ask("/health")
    except OSError: return None


def session():
    try: return json.loads(shell("run-as %s cat files/online.json" % APP))
    except ValueError: return {}


with tempfile.TemporaryDirectory() as place:
    server = subprocess.Popen([sys.executable, os.path.join(HERE, "..", "online", "dev", "google_server.py"), "--db", os.path.join(place, "check.sqlite3"), "--port", str(PORT)])
    try:
        check(bool(wait(answers, 20)), "server is there")
        token = ask("/register", {"name": "Geraet", "password": "device-password-1"})["token"]
        adb("uninstall", APP)
        check("Success" in adb("install", "-g", apk, limit=300), "installs")
        adb("reverse", "tcp:%d" % PORT, "tcp:%d" % PORT)
        address = "http://127.0.0.1:%d" % PORT
        text = json.dumps({"device": "app-emulator-1", "server": address, "stay": True, "token": token, "name": "", "owned": [], "rev": 0})
        with open(os.path.join(place, "online.json"), "w") as f: f.write(text)
        with open(os.path.join(place, "test_server.txt"), "w") as f: f.write(address)
        for name in ("online.json", "test_server.txt"): adb("push", os.path.join(place, name), "/data/local/tmp/" + name)
        print(shell("chmod 644 /data/local/tmp/online.json /data/local/tmp/test_server.txt; run-as %s mkdir -p files; run-as %s cp /data/local/tmp/online.json /data/local/tmp/test_server.txt files/; run-as %s ls files" % (APP, APP, APP)).strip())
        adb("logcat", "-c")
        print(shell("am start -W -n $(cmd package resolve-activity --brief %s | tail -1)" % APP).strip()[-300:])
        log = lambda: adb("logcat", "-d")
        answer = wait(lambda: re.search(r"Google Play: (ready|missing|failed)[^\n]*", log()), 90)
        time.sleep(3); picture("01_started")
        check(session().get("name") == "Geraet", "the game talks to the server and is signed in: %s" % session().get("name"))
        check(bool(answer), "the plugin asked Google and the answer reached the game: %s" % (answer.group(0).strip() if answer else "nothing"))
        # Leaving and returning asks again.
        shell("input keyevent 3"); time.sleep(3)
        shell("monkey -p %s -c android.intent.category.LAUNCHER 1" % APP); time.sleep(8); picture("02_returned")
        asked = lambda: len(re.findall(r"Google Play: connecting", log())) >= (1 if answer and answer.group(1) == "ready" else 2)
        check(bool(wait(asked, 60)), "coming back asks Google again")
        check(bool(shell("pidof " + APP).strip()), "the game is still running")
        lines = log().splitlines()
        with open(os.path.join(folder, "logcat.txt"), "w") as f: f.write("\n".join(lines))
        trouble = [l for i, l in enumerate(lines) if re.search(r"SCRIPT ERROR|USER ERROR|Fatal signal .*everything|godot.*E .*ERROR", l) or "FATAL EXCEPTION" in l and any("Process: " + APP in m for m in lines[i + 1:i + 12])]
        check(not trouble, "no crash and no script error")
        for line in trouble[:20]: print("   " + line[:240])
        for line in [l for l in lines if re.search(r"Billing|Google Play:|godot *:", l) and "ShaderGLES3" not in l][:50]: print("LOG " + line[:240])
    finally:
        # The server still writes to its database while it stops: the folder may only go afterwards.
        server.terminate()
        try: server.wait(20)
        except subprocess.TimeoutExpired: server.kill(); server.wait()
print("Android billing check: %d failures" % bad)
sys.exit(1 if bad else 0)
