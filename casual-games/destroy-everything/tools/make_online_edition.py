"""Turns THIS checkout into the online edition before an export (build machines only, do not commit the result).

  python3 tools/make_online_edition.py https://server.example

Both editions are the same app: same package id, same version, same save. The offline edition is what the
repository holds: no server address, no internet permission. This script adds exactly three things:
  - the feature tag "online_edition" to every export preset (core/build_info.gd looks at it)
  - the internet permission to the Android presets
  - the server address as project setting destroy_online/base_url
"""
import os,re,sys

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def convert(presets,project,address):
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:[0-9]+)?",address): raise ValueError("The server address must look like https://server.example")
    if "online_edition" in presets or "[destroy_online]" in project: raise ValueError("This checkout already is the online edition")
    count=presets.count('custom_features=""')
    if count!=presets.count("\nplatform="): raise ValueError("Unexpected export presets")
    presets=presets.replace('custom_features=""','custom_features="online_edition"')
    android=presets.count("permissions/vibrate=true")
    if android!=presets.count('platform="Android"'): raise ValueError("Unexpected Android presets")
    presets=presets.replace("permissions/vibrate=true","permissions/vibrate=true\npermissions/internet=true")
    return presets,project.rstrip("\n")+'\n\n[destroy_online]\nbase_url="%s"\n' % address

def main():
    if len(sys.argv)!=2: sys.exit(__doc__)
    paths=[os.path.join(ROOT,name) for name in ("export_presets.cfg","project.godot")]
    texts=[open(path,encoding="utf-8").read() for path in paths]
    try: result=convert(*texts,sys.argv[1].rstrip("/"))
    except ValueError as error: sys.exit("Not changed: %s" % error)
    for path,text in zip(paths,result): open(path,"w",encoding="utf-8").write(text)
    print("Online edition for %s" % sys.argv[1])

if __name__=="__main__": main()
