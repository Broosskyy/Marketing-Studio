"""Generate one self-contained offline edition from the three bilingual stories."""
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parent
stories = {}
for name in ("kids", "fantasy", "adults"):
    story = json.loads((root / (name + ".json")).read_text(encoding="utf-8"))
    assert set(story) == {"de", "en"}
    for translation in story.values():
        assert all(translation[key].strip() for key in ("title", "tag", "blurb", "ending"))
        assert len(translation["scenes"]) == 8
        for scene in translation["scenes"]:
            assert len(scene["options"]) == len(set(scene["options"])) == 3
            assert 0 <= scene["answer"] < 3
            if interaction := scene.get("interaction"):
                if interaction["kind"] == "code":
                    assert len(interaction["value"]) == 3 and interaction["value"].isascii()
                    assert interaction["value"].isdigit()
                    assert interaction["value"] in scene["options"][scene["answer"]]
                else:
                    assert interaction["kind"] == "bells"
                    assert sorted(interaction["order"]) == [0, 1, 2]
            assert all(scene[key].strip() for key in ("heading", "story", "question", "hint", "reveal"))
    assert [s["answer"] for s in story["de"]["scenes"]] == [s["answer"] for s in story["en"]["scenes"]]
    stories[name] = story
def encode(data):
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")


def images(editions):
    return {
        name: "data:image/jpeg;base64," + base64.b64encode(
            (root / "art" / (name + ".jpg")).read_bytes()
        ).decode("ascii")
        for name in editions
    }


template = (root / "template.html").read_text(encoding="utf-8")
(root / "index.html").write_text(
    template.replace("__STORIES__", encode(stories)).replace("__ART__", encode(images(stories))),
    encoding="utf-8",
)

# The free sample contains only the first children's scene.
sample = {}
for lang, translation in stories["kids"].items():
    sample[lang] = {
        **translation,
        "scenes": translation["scenes"][:1],
        "tag": "Kostenlose Spielprobe" if lang == "de" else "Free playable sample",
        "ending": (
            "Hier endet die Spielprobe. In der vollständigen Ausgabe geht die Spur "
            "weiter und ihr könnt zusätzlich den Fantasy-Fall und den Erwachsenenkrimi lösen."
            if lang == "de" else
            "This is the end of the preview. The full edition continues the trail "
            "and includes the fantasy and grown-up mysteries."
        ),
    }
(root / "spielprobe.html").write_text(
    template.replace("__STORIES__", encode({"kids": sample})).replace("__ART__", encode(images(("kids",)))).replace(
        'title: "Weihnachten mit einem Rätsel"', 'title: "Weihnachten mit einem Rätsel · Spielprobe"'
    ).replace('title: "A Christmas Mystery"', 'title: "A Christmas Mystery · Preview"')
    .replace("Im Lesemodus könnt ihr die vollständige Geschichte mit Auflösung lesen.",
             "Die Probe enthält die erste Szene.")
    .replace("Reading mode includes the full story and its ending.",
             "The preview contains the first scene."),
    encoding="utf-8",
)
