#!/usr/bin/env python3
"""Runs the real APK on a connected Android device or emulator and checks what only Android can show.

    python3 tools/android_device_check.py game.apk [picture folder] [--log-pictures]

Start, playing, the back key, leaving and returning, the save after the system ended the app,
no crash and no script error. --log-pictures prints small pictures into the log (CI).
Needs a debug APK, because the save is read with "run-as".
"""
import base64, io, json, os, re, subprocess, sys, time

APP = "com.broosskyy.destroyeverything"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
apk, folder = args[0], args[1] if len(args) > 1 else "device-pictures"
os.makedirs(folder, exist_ok=True)
good, bad = 0, 0


def adb(*command, binary=False, limit=60):
    done = subprocess.run(["adb", *command], capture_output=True, timeout=limit)
    return done.stdout if binary else (done.stdout + done.stderr).decode("utf-8", "replace")


def shell(command, **more):
    return adb("shell", command, **more)


def check(ok, text):
    global good, bad
    print(("PASS: " if ok else "FAIL: ") + text, flush=True)
    if ok: good += 1
    else: bad += 1
    return ok


def picture(name):
    raw = adb("exec-out", "screencap", "-p", binary=True)
    path = os.path.join(folder, name + ".png")
    with open(path, "wb") as f: f.write(raw)
    if "--log-pictures" in sys.argv:
        from PIL import Image
        small = Image.open(io.BytesIO(raw)).convert("RGB")
        small.thumbnail((480, 860))
        out = io.BytesIO(); small.save(out, "JPEG", quality=62)
        print("PICTURE %s %s" % (name, base64.b64encode(out.getvalue()).decode()), flush=True)
    return raw


def running(): return shell("pidof " + APP).strip()


def in_front():
    text = shell("dumpsys activity activities")
    return any(APP in line for line in text.splitlines() if re.search(r"(topResumedActivity|mResumedActivity|ResumedActivity:)", line))


def wait(test, seconds, step=0.5):
    end = time.time() + seconds
    while time.time() < end:
        if test(): return True
        time.sleep(step)
    return False


def save():
    try: return json.loads(shell("run-as %s cat files/progress.json" % APP))
    except ValueError: return {}


def tap(x, y, rest=1.2):
    """x and y as a share of the screen."""
    shell("input tap %d %d" % (x * width, y * height)); time.sleep(rest)


def drag(x1, y1, x2, y2, ms): shell("input swipe %d %d %d %d %d" % (x1 * width, y1 * height, x2 * width, y2 * height, ms))


def start():
    text = shell("am start -W -n $(cmd package resolve-activity --brief %s | tail -1)" % APP)
    if "Error" in text or "Status" not in text:
        text += shell("monkey -p %s -c android.intent.category.LAUNCHER 1" % APP)
    return text


size = re.findall(r"(\d+)x(\d+)", shell("wm size"))[-1]
width, height = int(size[0]), int(size[1])
release = shell("getprop ro.build.version.release").strip()
print("Device: Android %s (API %s), %dx%d, page size %s" % (release, shell("getprop ro.build.version.sdk").strip(), width, height, shell("getconf PAGE_SIZE").strip()))
shell("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put secure immersive_mode_confirmations confirmed")
adb("uninstall", APP)
check("Success" in adb("install", "-g", apk, limit=300), "installs")
adb("logcat", "-c")
print(start().strip())
check(wait(running, 20), "starts")
time.sleep(4); picture("01_loading")
time.sleep(22); picture("02_first_screen")
check(bool(running()) and in_front(), "first screen is reached")
# First start opens World Eater; the green button at the bottom starts the run.
tap(0.5, 0.958, 3.0); picture("03_run")
drag(0.5, 0.6, 0.8, 0.45, 2500); drag(0.5, 0.6, 0.2, 0.5, 2500); picture("04_run_later")
shell("input keyevent 4"); time.sleep(1.5); picture("05_back_in_run")
check(bool(running()) and in_front(), "back key during a run does not close the game")
shell("input keyevent 3"); time.sleep(3)
check(bool(save()), "leaving the game writes the save")
start(); time.sleep(4); picture("06_returned")
check(bool(running()) and in_front(), "returning works")
before = save()
shell("input keyevent 3"); time.sleep(2); shell("am kill " + APP); time.sleep(2)
if running(): shell("am force-stop " + APP)
start(); time.sleep(20); picture("07_started_again")
after = save()
check(bool(before) and all(before.get(k) == after.get(k) for k in ("coins", "eater_best", "language")), "the save survives when the system ends the app")
print("Memory: " + " ".join(re.findall(r"TOTAL(?: PSS)?:?\s+\d+", shell("dumpsys meminfo " + APP))[:1]))
log = adb("logcat", "-d", limit=120)
with open(os.path.join(folder, "logcat.txt"), "w") as f: f.write(log)
trouble = [l for l in log.splitlines() if re.search(r"FATAL EXCEPTION|SCRIPT ERROR|USER ERROR|ANR in " + APP + r"|Fatal signal|godot.*E .*ERROR", l)]
check(not trouble, "no crash and no script error")
for line in trouble[:20]: print("   " + line)
for line in [l for l in log.splitlines() if re.search(r"\bgodot\b", l, re.I)][:40]: print("LOG " + line[:200])
print("Android device check: %d failures (%d passed)" % (bad, good))
sys.exit(1 if bad else 0)
