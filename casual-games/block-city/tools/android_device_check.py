#!/usr/bin/env python3
"""Runs the real APK of Block City on a connected Android device or emulator.

    python3 tools/android_device_check.py game.apk [picture folder] [--log-pictures]

Start, first match, the back key, leaving and returning, the save after the system ended the app, Android's own
backup, no crash and no script error. --log-pictures prints small pictures into the log (CI).
Needs a debug APK, because the save is read with "run-as", and Pillow. MODERN_GRAPHICS=true: this device can draw in 3D.
"""
import base64, io, json, os, re, subprocess, sys, time
from PIL import Image

APP = "com.broosskyy.blockcity"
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
    # Android 7 sometimes hands over a damaged picture: take it again.
    for attempt in range(4):
        raw = adb("exec-out", "screencap", "-p", binary=True)
        try: whole = Image.open(io.BytesIO(raw)).convert("RGB"); break
        except (OSError, SyntaxError):
            if attempt == 3: raise
            time.sleep(1)
    if name is None: return whole
    path = os.path.join(folder, name + ".png")
    with open(path, "wb") as f: f.write(raw)
    if "--log-pictures" in sys.argv:
        small = Image.open(io.BytesIO(raw)).convert("RGB")
        small.thumbnail((480, 860))
        out = io.BytesIO(); small.save(out, "JPEG", quality=62)
        print("PICTURE %s %s" % (name, base64.b64encode(out.getvalue()).decode()), flush=True)
    return Image.open(io.BytesIO(raw)).convert("RGB")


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
    text = shell("run-as %s cat files/block_city.json" % APP)
    try: return json.loads(text)
    except ValueError:
        # Say whether the game wrote nothing or whether this check could not look.
        print("note: no save read: %s | files: %s" % (" ".join(text[:160].split()), " ".join(shell("run-as %s ls -la files" % APP)[:500].split())), flush=True)
        return {}


def tap(x, y, rest=1.2):
    """x and y as a share of the screen, in the direction it is held right now."""
    image = picture(None)
    shell("input tap %d %d" % (x * image.width, y * image.height)); time.sleep(rest)


def start():
    text = shell("am start -W -n $(cmd package resolve-activity --brief %s | tail -1)" % APP)
    if "Error" in text or "Status" not in text:
        text += shell("monkey -p %s -c android.intent.category.LAUNCHER 1" % APP)
    return text


foreign = []


def clear_messages():
    """Another app of the test device can crash, and Android then puts "Messenger has stopped" on top of the game
    (run 51687726263). A message about the game itself stays: that would be a real fault."""
    hit = re.search(r"mCurrentFocus=.*Application (?:Error|Not Responding): ([\w.]+)", shell("dumpsys window windows"))
    if hit and hit.group(1) != APP:
        foreign.append(hit.group(1)); print("note: message about another app closed: " + hit.group(1))
        shell("am broadcast -a android.intent.action.CLOSE_SYSTEM_DIALOGS; am force-stop " + hit.group(1)); time.sleep(1.5)


def green_button(image):
    """Middle of the lowest wide green button, as parts of the picture."""
    small = image.convert("RGB").resize((240, 135)); rows = []
    for y in range(135):
        line = [x for x in range(240) if (lambda c: 170 < c[1] and c[0] < 95 and 70 < c[2] < 150)(small.getpixel((x, y)))]
        if len(line) > 50: rows.append((y, sum(line) / len(line)))
    if not rows: return None
    last = [r for r in rows if rows[-1][0] - r[0] < 20]
    return sum(r[1] for r in last) / len(last) / 240, sum(r[0] for r in last) / len(last) / 135


def first_page(seconds=75):
    """Waits for the green PLAY button. A device that just booted may put its own start screen on top once."""
    end, again = time.time() + seconds, 0
    while True:
        clear_messages(); image = picture(None); found = green_button(image)
        if (found and in_front()) or time.time() > end: return image, found
        if running() and not in_front() and again < 2: again += 1; print("note: started again, another screen was on top"); start()
        time.sleep(2)


def colours(image): return len(image.resize((80, 40)).getcolors(3200))


def configuration(): return (shell("am get-config").splitlines() or [""])[0].strip()


def app_trouble(lines):
    """Crashes and script errors of the game. Other apps of the test device crash now and then too; they do not count."""
    found = []
    for i, line in enumerate(lines):
        if re.search(r"SCRIPT ERROR|USER ERROR|ANR in " + re.escape(APP) + r"|Fatal signal .*\(\S*blockcity\)|godot.*E .*ERROR", line): found.append(line)
        elif "FATAL EXCEPTION" in line and any("Process: " + APP in l for l in lines[i + 1:i + 12]): found.append(line)
    return found


def settled(quiet=10, seconds=90):
    """A device that just booted still changes its display settings, and Android restarts every app then.
    Waits until they stay the same for a while."""
    end, last, since = time.time() + seconds, None, time.time()
    while time.time() < end:
        now = [configuration()] + re.findall(r"DisplayCutout\{insets=Rect\([^)]*\)", shell("dumpsys window displays"))[:1]
        if now != last: last, since = now, time.time()
        elif time.time() - since >= quiet: return True
        time.sleep(1)
    return False


modern = os.environ.get("MODERN_GRAPHICS") == "true"
api = int(shell("getprop ro.build.version.sdk"))
print("Device: Android %s (API %d), %s, page size %s" % (shell("getprop ro.build.version.release").strip(), api, shell("wm size").strip(), shell("getconf PAGE_SIZE").strip()))
shell("settings put global window_animation_scale 0; settings put global transition_animation_scale 0; settings put secure immersive_mode_confirmations confirmed")
adb("uninstall", APP)
check("Success" in adb("install", "-g", apk, limit=300), "installs")
print("Device settled: %s, %s" % (settled(), configuration()))
adb("logcat", "-c")
print(start().strip()[-300:])
check(wait(running, 20), "starts")
time.sleep(3); picture("01_loading")
image, play = first_page(); picture("02_first_page")
check(play is not None and in_front(), "the first page with PLAY is reached")
check(image.width > image.height, "the game is held sideways (%dx%d)" % image.size)
# The very first match: the controls are explained, then the city is built.
if play: tap(play[0], play[1], 2.5)
image = picture("03_controls"); go = green_button(image)
check(go is not None, "the controls are explained before the first match")
if go: tap(go[0], go[1], 60.0 if modern else 30.0)
image = picture("04_match")
check(bool(running()) and in_front(), "the game runs after the start of a match")
check(save().get("helped") is True, "the save remembers that the controls were explained")
drew = colours(image) > 400 and green_button(image) is None
print("Picture of the match: %d colours" % colours(image))
if modern:
    check(drew, "the city is drawn in 3D")
    w, h = image.size
    shell("input swipe %d %d %d %d 1500" % (w * 0.12, h * 0.8, w * 0.12, h * 0.55)); shell("input swipe %d %d %d %d 800" % (w * 0.55, h * 0.5, w * 0.42, h * 0.5)); time.sleep(2)
    after = picture("05_walked")
    check(after.tobytes()[::997] != image.tobytes()[::997], "walking and looking around change the picture")
    shell("input keyevent 4"); time.sleep(2.5); image = picture("06_pause")
    check(in_front() and green_button(image) is not None, "the back key pauses the match")
    shell("input keyevent 4"); time.sleep(2.5); shell("input keyevent 3"); time.sleep(3); start()
    # A slow emulator shows a black picture for up to 12 seconds after the return (measured below as well).
    for wait in range(8):
        time.sleep(3); image = picture(None)
        if colours(image) > 40: break
    time.sleep(1.5); image = picture("07_pause_after_leaving")
    check(green_button(image) is not None, "a match waits when the player leaves the app")
    # Out of the match: the wide button below CONTINUE.
    shell("am force-stop " + APP); time.sleep(1); start()
else:
    print("note: this device cannot draw in 3D, the game says so on a page of its own")
    shell("input keyevent 4"); time.sleep(2.5)
image, play = first_page(); picture("08_first_page_again")
check(play is not None, "back on the first page")
# The three buttons below PLAY: each page opens, and the back key closes it.
if play:
    for name, x in (("figure", play[0] - 0.13), ("progress", play[0]), ("settings", play[0] + 0.13)):
        before = picture(None); tap(x, play[1] + 0.13, 2.5); page = picture("09_" + name); shell("input keyevent 4"); time.sleep(2)
        check(green_button(page) is None and green_button(picture(None)) is not None and in_front(), "the page %s opens and the back key closes it" % name)
# Leave and return, slowly and quickly: a picture that stays black once in a while is a real fault.
times = []
for turn in range(12):
    shell("input keyevent 3"); time.sleep(2.5 if turn < 4 else 0.15 * (turn % 6))
    start(); since = time.time(); shown = False
    while not shown and time.time() - since < 25:
        time.sleep(0.5); shown = in_front() and colours(picture(None)) > 200
        if not in_front() and time.time() - since > 6: start()
    times.append(time.time() - since if shown else -1.0)
    if not shown: picture("10_return_%d" % turn)
check(bool(running()) and min(times) >= 0, "returning works 12 times, picture is back after %s s" % ", ".join("%.0f" % t for t in times))
# The system ends the app in the background, and the player changes the font size of the phone.
shell("input keyevent 3"); time.sleep(2); shell("am kill " + APP); time.sleep(2)
if running(): shell("am force-stop " + APP)
shell("run-as %s sed -i -E 's/\"coins\": *[0-9.]+/\"coins\":4321/' files/block_city.json" % APP)
shell("settings put system font_scale 1.3"); time.sleep(1); start(); time.sleep(3); play = first_page()[1]; picture("11_started_again")
check(play is not None and save().get("coins") == 4321 and save().get("helped") is True, "the save survives the end of the app, a larger system font harms nothing")
shell("input keyevent 4"); time.sleep(3)
check(not in_front(), "the back key on the first page leaves the game")
check(save().get("coins") == 4321, "leaving keeps the save")
# New phone: Android's own backup brings the save back (tested with the system's local test storage).
if api >= 28:
    for attempt in range(20):
        local = re.search(r"\S*LocalTransport\S*", shell("bmgr list transports"))
        if local: break
        if attempt % 5 == 4: shell("bmgr transport -c com.android.localtransport/.LocalTransport")
        time.sleep(3)
    # Android never backs up an app that was stopped by force: open it once and leave it.
    start(); time.sleep(5); first_page(); shell("input keyevent 3"); time.sleep(3); shell("am kill " + APP); time.sleep(1)
    shell("settings put secure backup_local_transport_parameters 'is_encrypted=true'; bmgr enable true")
    if local: print(shell("bmgr transport " + local.group(0)).strip())
    for attempt in range(3):
        result = shell("bmgr backupnow " + APP).strip(); print(result[-300:])
        if "finished with result: Success" in result: break
        time.sleep(5)
    adb("uninstall", APP); adb("install", "-g", apk, limit=300); time.sleep(3)
    start(); time.sleep(3); first_page(); picture("12_new_phone"); time.sleep(1)
    check(save().get("coins") == 4321, "the save comes back on a new phone (Android backup)%s" % ("" if local else ", the system had no test storage"))
print("Memory: " + " ".join(re.findall(r"TOTAL(?: PSS)?:?\s+\d+", shell("dumpsys meminfo " + APP))[:1]))
log = adb("logcat", "-d", limit=120)
with open(os.path.join(folder, "logcat.txt"), "w") as f: f.write(log)
trouble = app_trouble(log.splitlines())
check(not trouble, "no crash and no script error")
for line in trouble[:6]: print("   " + line)
for line in [l for l in log.splitlines() if re.search(r" (Godot|godot|GodotActivity) *:", l) and "ShaderGLES3" not in l][-60:]: print("LOG " + line[:200])
print("Android device check: %d failures (%d passed)" % (bad, good))
sys.exit(1 if bad else 0)
