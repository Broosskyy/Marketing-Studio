"""Finishes a Godot web export folder: build number and the service worker (deploy/web_worker.js).

  python3 tools/finish_web_export.py FOLDER BUILD_ID

The version of the worker is a fingerprint of the exported files: publishing the same game twice is not an update."""
import hashlib,json,os,sys

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKER="index.service.worker.js"
FILES=["index.html","index.js","index.wasm","index.pck","index.audio.worklet.js","index.audio.position.worklet.js","index.png","index.icon.png",
    "index.apple-touch-icon.png","index.manifest.json","index.144x144.png","index.180x180.png","index.512x512.png"]

def main():
    if len(sys.argv)!=3: sys.exit(__doc__)
    folder,build=sys.argv[1:]
    digest=hashlib.sha256()
    for name in FILES:
        path=os.path.join(folder,name)
        if not os.path.isfile(path) or not os.path.getsize(path): sys.exit("Missing in the export: %s" % name)
        digest.update(name.encode()+b"\0"+open(path,"rb").read())
    page=open(os.path.join(folder,"index.html"),encoding="utf-8").read()
    if '"serviceWorker":"%s"' % WORKER not in page: sys.exit("The page does not start the service worker (progressive_web_app in export_presets.cfg)")
    worker=open(os.path.join(ROOT,"deploy","web_worker.js"),encoding="utf-8").read()
    for mark,value in (("__VERSION__",digest.hexdigest()[:16]),("__FILES__",json.dumps(FILES))):
        if worker.count(mark)!=1: sys.exit("deploy/web_worker.js: %s expected once" % mark)
        worker=worker.replace(mark,value)
    open(os.path.join(folder,WORKER),"w",encoding="utf-8").write(worker)
    offline=os.path.join(folder,"index.offline.html")
    if os.path.exists(offline): os.remove(offline)
    open(os.path.join(folder,"build.txt"),"w").write(build+"\n")
    open(os.path.join(folder,".nojekyll"),"w").close()
    print("Web export finished: %s (%s)" % (build,digest.hexdigest()[:16]))

if __name__=="__main__": main()
