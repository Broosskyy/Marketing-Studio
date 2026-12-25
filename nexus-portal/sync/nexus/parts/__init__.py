"""Builders of the portal's parts, in this order: whoever is a parent comes before its children."""
from . import builds, comparisons, documents, figures, films, gear, pilots, preview, quality, starts, weapons, worlds

ORDER = [preview.build, figures.build, worlds.build, pilots.build, starts.build, weapons.build, gear.build, films.build, comparisons.build, quality.build, documents.build, builds.build]
