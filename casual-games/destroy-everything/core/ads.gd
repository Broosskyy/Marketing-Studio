extends RefCounted
# Rewarded-ad bridge. Every placement is opt-in and declining never removes anything
# the player already earned (see MONETIZATION.md).
#
# No ad SDK is integrated yet: in this build the "ad" completes immediately so the
# revive and double-reward flows can be played and tested end to end. Replace the
# body of show_rewarded() with the provider call (e.g. AdMob rewarded) and invoke
# done.call(true) only from the provider's verified reward callback.
const PLACEMENTS = ["revive", "double_coins"]

static func provider_ready() -> bool:
	return false

static func show_rewarded(placement: String, done: Callable) -> void:
	if placement not in PLACEMENTS:
		done.call(false)
		return
	done.call(true)
