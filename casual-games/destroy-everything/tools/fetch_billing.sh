#!/bin/bash
# Builds the Google Play purchase plugin (MIT) into addons/ of THIS checkout. Build machines only, not committed:
# the offline edition must not contain it. Needs git, Java 17 or newer and the Android SDK (ANDROID_HOME).
#   tools/fetch_billing.sh && python3 tools/make_online_edition.py https://server.example --billing
set -euo pipefail
version=3.3.0
commit=e494f370ee591fa11823ad2749a070ed1149de99
source=https://github.com/godot-sdk-integrations/godot-google-play-billing.git
project="$(cd "$(dirname "$0")/.." && pwd)"
target="$project/addons/GodotGooglePlayBilling"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
git init -q "$work"
git -C "$work" fetch -q --depth 1 "$source" "$commit"
git -C "$work" checkout -q FETCH_HEAD
test "$(git -C "$work" rev-parse HEAD)" = "$commit"
# The library servers sometimes refuse many downloads at once; what has arrived is kept.
for try in 1 2 3; do
	if (cd "$work" && ./gradlew --no-daemon -q assemble); then break; fi
	test "$try" -lt 3 || exit 1
	sleep 30
done
grep -q "version=\"$version\"" "$work/addons/GodotGooglePlayBilling/plugin.cfg"
rm -rf "$target"
mkdir -p "$project/addons"
cp -r "$work/addons/GodotGooglePlayBilling" "$target"
test -s "$target/bin/release/GodotGooglePlayBilling-release.aar"
test -s "$target/bin/debug/GodotGooglePlayBilling-debug.aar"
echo "Google Play Billing plugin $version is in addons/"
