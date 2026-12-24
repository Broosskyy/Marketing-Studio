"""Builders of the catalogue, one per area. Later ones may use what earlier ones added."""
from . import figures, gear, pilots, starts, weapons, worlds

ORDER = [figures.build, worlds.build, pilots.build, starts.build, weapons.build, gear.build]
