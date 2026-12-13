"""Generate one self-contained offline edition from the three bilingual stories."""
import argparse
import base64
import json
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--checkout-url", help="Approved HTTPS checkout for the release sample")
args = parser.parse_args()
if args.checkout_url:
    try:
        checkout = urlsplit(args.checkout_url)
        valid = (
            checkout.scheme == "https" and checkout.hostname and "." in checkout.hostname
            and checkout.username is None and checkout.password is None and not checkout.fragment
            and not any(ch.isspace() or ord(ch) < 32 or ch == "\\" for ch in args.checkout_url)
        )
    except ValueError:
        valid = False
    if not valid:
        parser.error("The checkout must be an HTTPS URL without credentials or a fragment.")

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
    template.replace("__STORIES__", encode(stories)).replace("__ART__", encode(images(stories)))
    .replace("__PREVIEW__", "null"),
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
def render_sample(checkout_url):
    return (
        template.replace("__STORIES__", encode({"kids": sample}))
        .replace("__ART__", encode(images(("kids",))))
        .replace("__PREVIEW__", encode({"checkoutUrl": checkout_url}))
    )


(root / "spielprobe.html").write_text(render_sample(None), encoding="utf-8")
if args.checkout_url:
    release = root / "edition" / "Spielprobe-Release.html"
    release.parent.mkdir(exist_ok=True)
    release.write_text(render_sample(args.checkout_url), encoding="utf-8")
    print(release)
