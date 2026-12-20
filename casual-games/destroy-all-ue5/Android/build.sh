#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${TOOLS:?Set TOOLS to the Android build-tools directory}" "${ANDROID_JAR:?Set ANDROID_JAR to the platform android.jar}" "${SIGNING_KEY:?Set SIGNING_KEY to an external test keystore}" "${KS_PASS:?Provide KS_PASS in the environment}"
out=$(mktemp -d)
mkdir -p "$out/assets" "$out/classes"
cp '../DESTROY ALL.html' "$out/assets/index.html"
"$TOOLS/aapt2" compile --dir res -o "$out/resources.zip"
"$TOOLS/aapt2" link -I "$ANDROID_JAR" --manifest AndroidManifest.xml -A "$out/assets" -o "$out/game.apk" "$out/resources.zip"
if [ -n "${ECJ:-}" ]; then
 java -jar "$ECJ" -1.8 -proc:none -cp "$ANDROID_JAR" -d "$out/classes" GameActivity.java
else
 javac -source 8 -target 8 -cp "$ANDROID_JAR" -d "$out/classes" GameActivity.java
fi
"$TOOLS/d8" --min-api 26 --lib "$ANDROID_JAR" --output "$out" "$out"/classes/games/portazure/destroyall/*.class
(cd "$out" && zip -q game.apk classes.dex)
"$TOOLS/zipalign" -f 4 "$out/game.apk" "$out/aligned.apk"
apk=${APK_OUT:-"$out/DestroyAll.apk"}
"$TOOLS/apksigner" sign --ks "$SIGNING_KEY" --ks-pass env:KS_PASS --out "$apk" "$out/aligned.apk"
"$TOOLS/apksigner" verify --verbose "$apk"
"$TOOLS/zipalign" -c 4 "$apk"
unzip -p "$apk" assets/index.html | cmp - '../DESTROY ALL.html'
echo "$apk"
