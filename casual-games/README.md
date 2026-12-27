# Casual Games Studio — development branch

Standalone Godot 4 / GDScript / Compatibility 2D portfolio. Existing Marketing-Studio products, children’s games and Loot Launch are out of scope. Never deploy the private repository wholesale.

## Projects

| Title (working name) | Status |
| --- | --- |
| Destroy Everything | First source prototype; untested in Godot |
| [Affenkäfig](affenkaefig/) | Playable first version, browser 3D (three.js) |
| Dig to Hell | Planned |
| Fat Duck | Planned |
| Trash to Cash | Planned |
| Toilet Empire | Planned |
| Potato vs. Everything | Planned |

Open `destroy-everything/project.godot` in Godot 4.x and run F5. No dependencies, ads, accounts or assets from external sources in this prototype. Tap or click blocks, spend coins on power and automatic drones, clear boards, build deterministic combos. Local progress saves periodically and on pause/close. Partial board progress is not persisted. Basic generated sounds and particles; no final artwork or German translation yet. The world labels currently change but the board mechanics do not.

Core modules live under destroy-everything/core until a second project validates the shared API. Keep builds and user data separate per title.

## Test gate before any release

- Import and run headless: `godot --headless --path destroy-everything --editor --import --quit` (from casual-games).
- Launch smoke test: `godot --headless --path destroy-everything --quit-after 120`.
- Manually test first hit, five-break chain, stage clear, purchase costs and insufficient coins, automatic hits, save/restart, corrupted primary save recovery, toggling effects and audio.
- Check responsive touch and mouse at portrait/landscape, window resize, Android hardware, desktop and browser. Measure FPS before publishing.
- Add proper cartoon art, stronger reward animations, accessibility, localization, and a balanced progression curve.
- Add tests and export presets before generating Windows, Android APK/AAB or web builds.

## Distribution and monetization

First target Android, Windows and browser. Steam excluded for now; Apple later. Free public builds only after tests and approvals. itch.io and browser portals are candidates. No paid services or additional spend without owner approval. Do not mix this with child-directed products; review audience, privacy, consent, store rules, age ratings and platform-specific ad/payment SDKs before enabling revenue. No paid random rewards or artificial loss pressure. Ads never required to claim earned rewards. Optional purchases should be transparent and fixed-price. No credentials in Git.

## Status

Initial source files committed to feature/casual-games-core on 2026-12-13. Godot was unavailable in the authoring runtime. No engine execution, export, store submission, monetization, production deploy, or main-branch merge has been performed. Next: engine validation and a polished vertical slice of Destroy Everything before expanding to the other five games.
