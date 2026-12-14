# World Eater generated asset kit

V0.38 ships an actual compact generated blue button four generated action/navigation icons, and four generated player/boss sprites, derived from the blank UI atlases. Full-resolution source art remains in the separately prepared 207-PNG kit. Copy its art/world_eater directory contents to this game's art/world_eater directory before committing the full kit. The run/dash sequence depicts the yellow MK III robot, so it is only animated at that evolution stage. Existing preview WebPs remain as fallback. No downloaded assets at runtime; all textures are imported by Godot. Missing optional artwork preserves the previous sprites and styles.

The kit includes three region palettes, bosses, four evolution forms, run/dash frames, explosion frames, UI frames and icons. Static example cooldown, pass progress, and toggle reference art is deliberately not wired as a dynamic meter. Actual button text, availability, prices and cooldowns are live controls. All atlas crops still need final in-game visual QA. No changes to loot or purchases.

V0.39 adds four generated sprites (three evolved forms and cargo truck), checksummed compact WebP atlas. The loader prefers per-asset PNG or WebP imports before the compact atlases. Energy is a live progress meter, and all four forms have procedural movement while the supplied MK III frame sequence remains optional. Full-resolution source art remains outside the repository until transfer.

V0.39 high-resolution batch: 16 individually checksum-verified WebP files (up to 256 px) installed for all four player forms, three enemies, three bosses, truck, repair pad, vent, energy pickup and joystick base/knob. Imported from the existing generated kit; compact atlases retained as fallbacks. The remaining original kit files are not yet in the repo.

V0.42: three packed UI/FX atlases supply 65 named regions; live buttons, bars, navigation, inventory, shop, reward and combat effects use them where appropriate. Decorative/reference art not yet attached to a specific screen remains available for future layouts. Damage and rewards are unchanged.
