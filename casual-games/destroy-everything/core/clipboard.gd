extends RefCounted
# Copy and paste that report what really happened. Browsers may refuse both; then copying falls back to a
# text file in the downloads and pasting to the browser's own input box.
enum {FAILED, COPIED, SAVED_AS_FILE}
# JavaScript only keeps a callback alive while the game holds it.
static var held: Array = []

# done(result): one of the values above.
static func copy(text: String, file_name: String, done: Callable) -> void:
	if not OS.has_feature("web"):
		if not DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD):
			done.call(FAILED)
			return
		DisplayServer.clipboard_set(text)
		# Android writes on another thread a moment later, so reading back at once would find the old text.
		var tree := Engine.get_main_loop() as SceneTree
		for attempt in range(10):
			if DisplayServer.clipboard_get()==text:
				break
			await tree.create_timer(0.1,true,false,true).timeout
		var copied := DisplayServer.clipboard_get()==text
		# tools/android_device_check.py looks for this line.
		print("Clipboard: " + ("copied" if copied else "copying failed"))
		if done.is_valid(): done.call(COPIED if copied else FAILED)
		return
	_listen("deCopied",func(args: Array) -> void:
		var copied: bool = args.size()>0 and args[0]==true
		if not copied:
			JavaScriptBridge.download_buffer(text.to_utf8_buffer(),file_name,"text/plain")
		done.call(COPIED if copied else SAVED_AS_FILE))
	JavaScriptBridge.eval("""(function(t){
		var old=function(){var a=document.createElement('textarea');a.value=t;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();var ok=false;try{ok=document.execCommand('copy');}catch(e){}a.remove();var c=document.getElementById('canvas');if(c)c.focus();return ok;};
		if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(function(){window.deCopied(true);},function(){window.deCopied(old());});}
		else{window.deCopied(old());}
	})(%s)""" % JSON.stringify(text),true)

# done(text): empty when the player gave nothing.
static func paste(question: String, done: Callable) -> void:
	if not OS.has_feature("web"):
		done.call(DisplayServer.clipboard_get())
		return
	_listen("dePasted",func(args: Array) -> void: done.call(str(args[0]) if args.size()>0 and args[0]!=null else ""))
	JavaScriptBridge.eval("""(function(q){
		var ask=function(){window.dePasted(window.prompt(q,'')||'');};
		if(navigator.clipboard&&navigator.clipboard.readText){navigator.clipboard.readText().then(function(t){t?window.dePasted(t):ask();},ask);}
		else{ask();}
	})(%s)""" % JSON.stringify(question),true)

static func _listen(name: String, action: Callable) -> void:
	var callback: JavaScriptObject = JavaScriptBridge.create_callback(action)
	held = held.filter(func(entry: Array) -> bool: return entry[0]!=name)
	held.append([name,callback])
	JavaScriptBridge.get_interface("window")[name] = callback
