"""Puts the address of the privacy policy and the privacy contact into THIS checkout before an export
(build machines only, do not commit the result). Both come from the environment and may be empty:

  DE_PRIVACY_URL=https://example.com/privacy DE_CONTACT=hello@example.com python3 tools/set_app_info.py

The game shows them on its page "Privacy & licences" (ui/about_page.gd). Empty values change nothing.
"""
import os,re,sys

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def convert(project,address,contact):
    if "[destroy_info]" in project: raise ValueError("This checkout already has app info")
    if address and not re.fullmatch(r"https://[^\s\"\\]{4,300}",address): raise ValueError("DE_PRIVACY_URL must be a public https address")
    if contact and not re.fullmatch(r"[^\r\n\"\\]{3,120}",contact): raise ValueError("DE_CONTACT must be one short line without quotes")
    lines=[line for line,value in (('privacy_url="%s"'%address,address),('contact="%s"'%contact,contact)) if value]
    return project.rstrip("\n")+"\n\n[destroy_info]\n"+"\n".join(lines)+"\n" if lines else project

def main():
    path=os.path.join(ROOT,"project.godot"); address=os.environ.get("DE_PRIVACY_URL","").strip(); contact=os.environ.get("DE_CONTACT","").strip()
    text=open(path,encoding="utf-8").read()
    try: result=convert(text,address,contact)
    except ValueError as error: sys.exit("Not changed: %s" % error)
    if result!=text: open(path,"w",encoding="utf-8").write(result)
    print("Privacy address: %s, contact: %s" % ("set" if address else "missing","set" if contact else "missing"))
    if not (address and contact): print("::warning::DE_PRIVACY_URL or DE_CONTACT is not set. Google Play wants both before the closed test (docs/store/PLAY_CONSOLE.md).")

if __name__=="__main__": main()
