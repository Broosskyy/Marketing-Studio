"""Finishes a Godot web export folder: loading bar and link preview (deploy/web_head.html), build number and
the service worker (deploy/web_worker.js).

  python3 tools/finish_web_export.py FOLDER BUILD_ID [ADDRESS]

ADDRESS is the public https address of the page. Messengers only show the preview picture with a full address.
The version of the worker is a fingerprint of the exported files: publishing the same game twice is not an update."""
import hashlib,html,json,os,shutil,sys

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKER="index.service.worker.js"
FILES=["index.html","index.js","index.wasm","index.pck","index.audio.worklet.js","index.audio.position.worklet.js","index.png","index.icon.png",
    "index.apple-touch-icon.png","index.manifest.json","index.144x144.png","index.180x180.png","index.512x512.png"]

# Text beside the progress bar: percent while loading, then the game unpacks for a moment.
TEXT_SCRIPT="""					const text = document.getElementById('status-text'), percent = Math.min(100, Math.floor(100 * current / total));
					if (!text) return;	// one last report after the picture of the start is gone
					text.textContent = percent < 100 ? `${text.dataset.load} ${percent} %` : text.dataset.start;
					clearTimeout(text.stalled);
					if (percent < 100) {
						text.stalled = setTimeout(() => { text.textContent = `${text.dataset.wait} ${percent} %`; }, 12000);
					}
"""
# A lost connection leaves a plain sentence and a button instead of a technical English message alone.
FAILURE_SCRIPT="""		{
			const words = document.getElementById('status-text').dataset, reason = document.createElement('small'), title = document.createElement('b'), retry = document.createElement('button');
			while (statusNotice.firstChild) {
				reason.appendChild(statusNotice.firstChild);
			}
			title.textContent = words.failed;
			retry.textContent = words.retry;
			retry.addEventListener('click', () => window.location.reload());
			statusNotice.append(title, words.hint, document.createElement('br'), reason, retry);
		}
"""
TEXT_LANGUAGE="""		<script>
{
	const text = document.getElementById('status-text'), german = (navigator.language || '').toLowerCase().startsWith('de');
	text.dataset.load = german ? 'Lade …' : 'Loading …';
	text.dataset.wait = german ? 'Warte auf Verbindung …' : 'Waiting for connection …';
	text.dataset.start = german ? 'Startet …' : 'Starting …';
	text.dataset.failed = german ? 'Das Spiel konnte nicht geladen werden.' : 'The game could not be loaded.';
	text.dataset.hint = german ? 'Prüfe deine Verbindung und versuche es noch einmal.' : 'Check your connection and try again.';
	text.dataset.retry = german ? 'Noch einmal laden' : 'Load again';
	text.textContent = text.dataset.load;
}
		</script>
"""

def mend(folder):
    """Godot 4.8 swallows a connection that breaks in the middle of a file and waits forever. Handing the error on
    makes its own four attempts work."""
    path=os.path.join(folder,"index.js"); code=open(path,encoding="utf-8").read()
    old="""				onloadprogress(reader, controller).then(function () {
					controller.close();
				});
"""
    if code.count(old)!=1: sys.exit("index.js looks different: is the loader of this Godot version already mended?")
    open(path,"w",encoding="utf-8").write(code.replace(old,old.replace("				});\n","				}, function (err) {\n					controller.error(err);\n				});\n")))

def dress(folder,address):
    """The page of the export with our own loading bar and the preview for shared links."""
    path=os.path.join(folder,"index.html"); page=open(path,encoding="utf-8").read()
    head=open(os.path.join(ROOT,"deploy","web_head.html"),encoding="utf-8").read()
    if address:
        address=html.escape(address.rstrip("/")+"/",quote=True)
        head+='\t\t<meta property="og:url" content="%s">\n\t\t<meta property="og:image" content="%sshare.jpg">\n\t\t<meta name="twitter:card" content="summary_large_image">\n' % (address,address)
        shutil.copyfile(os.path.join(ROOT,"online","site","img","share.jpg"),os.path.join(folder,"share.jpg"))
    bar='<progress id="status-progress"></progress>\n'; step="\t\t\t\t\tstatusProgress.max = total;\n"; start='\t\t<script src="index.js"></script>\n'; failed="\t\tsetStatusMode('notice');\n\t\tinitializing = false;\n"
    for mark,value in (("\t</head>",head+"\t</head>"),(bar,bar+'\t\t\t<div id="status-text"></div>\n'),(step,step+TEXT_SCRIPT),(failed,FAILURE_SCRIPT+failed),(start,TEXT_LANGUAGE+start)):
        if page.count(mark)!=1: sys.exit("The page of the export looks different, expected once: %r" % mark)
        page=page.replace(mark,value)
    open(path,"w",encoding="utf-8").write(page)

def main():
    if len(sys.argv) not in (3,4): sys.exit(__doc__)
    folder,build=sys.argv[1:3]; address=sys.argv[3] if len(sys.argv)==4 else ""
    if address and not address.startswith("https://"): sys.exit("The address must start with https://")
    mend(folder); dress(folder,address)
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
