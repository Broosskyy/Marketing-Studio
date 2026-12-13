"""Play all stories at narrow width and verify reading and hint behavior."""
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
source = (root / "index.html").read_text(encoding="utf-8")
checkout = "https://checkout.example.invalid/christmas"
with TemporaryDirectory() as fixture:
    fixture = Path(fixture)
    for name in ("build.py", "template.html", "kids.json", "fantasy.json", "adults.json"):
        copy2(root / name, fixture / name)
    copytree(root / "art", fixture / "art")
    failed = subprocess.run(
        [sys.executable, str(fixture / "build.py"), "--checkout-url", "javascript:alert(1)"],
        capture_output=True,
    )
    assert failed.returncode != 0
    subprocess.run([sys.executable, str(fixture / "build.py"), "--checkout-url", checkout],
                   check=True, capture_output=True)
    launch_sample = (fixture / "edition" / "Spielprobe-Release.html").read_text(encoding="utf-8")
    assert checkout not in (fixture / "index.html").read_text(encoding="utf-8")
    assert checkout not in (fixture / "spielprobe.html").read_text(encoding="utf-8")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
    errors = []
    for language in ("de", "en"):
        for edition in ("kids", "fantasy", "adults"):
            page = browser.new_page(viewport={"width": 320, "height": 650}, locale="de-DE")
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.set_content(source)
            if language == "en":
                page.locator("#lang").click()
            page.locator("#" + edition + " button").last.click()
            assert page.locator("#content article").count() == 9
            assert page.locator("#options").count() == 0
            assert page.locator("#content img").evaluate("img => img.complete && img.naturalWidth > 0")
            ending = page.evaluate(f"stories.{edition}.{language}.ending")
            assert " ".join(ending.split()) in " ".join(
                page.locator("#content article").last.inner_text().split()
            )
            page.locator("#home").click()
            page.locator("#" + edition + " button").first.click()
            for step in range(8):
                assert page.evaluate("document.documentElement.scrollWidth") == 320
                scene = page.evaluate(f"stories.{edition}.{language}.scenes[{step}]")
                page.locator("article > details:not(#recap) > summary").click()
                assert page.locator("article > details:not(#recap)").get_attribute("open") is not None
                interaction = scene.get("interaction", {})
                if interaction.get("kind") == "code":
                    page.locator("#code").fill("111")
                    page.locator("#code").press("Enter")
                    assert page.locator("#result").inner_text()
                    assert page.locator("#next").count() == 0
                    page.locator("#code").fill(interaction["value"])
                    page.locator("#code").press("Enter")
                elif interaction.get("kind") == "bells":
                    assert page.locator("#bell-check").is_disabled()
                    for index in (0, 1, 2):
                        page.locator("#bells button").nth(index).click()
                    page.locator("#bell-check").click()
                    assert page.locator("#result").inner_text()
                    assert page.locator("#next").count() == 0
                    for _ in range(2):
                        page.locator("#bell-remove").click()
                    page.locator("#lang").click()
                    assert page.locator("#bells button").first.is_disabled()
                    page.locator("#lang").click()
                    for index in interaction["order"][1:]:
                        page.locator("#bells button").nth(index).click()
                    page.locator("#bell-check").click()
                else:
                    answer = scene["answer"]
                    wrong = page.locator("#options button").nth((answer + 1) % 3)
                    wrong.click()
                    assert wrong.is_disabled()
                    assert page.locator("#next").count() == 0
                    page.locator("#options button").nth(answer).click()
                if step == 0:
                    page.locator("#lang").click()
                    assert page.locator("#next").is_visible()
                    page.locator("#lang").click()
                page.locator("#next").click()
            assert page.locator("#content h2").inner_text() == (
                "Auflösung" if language == "de" else "The ending"
            )
            print(edition, language, "play + reading OK")
            page.close()
    preview = browser.new_page(viewport={"width": 320, "height": 650}, locale="de-DE")
    preview.set_content(Path(__file__).with_name("spielprobe.html").read_text(encoding="utf-8"))
    assert preview.evaluate("Object.keys(stories)") == ["kids"]
    assert preview.evaluate("Object.values(stories.kids).every(story => story.scenes.length === 1)")
    assert preview.locator("#fantasy, #adults").count() == 0
    persist = browser.new_page(viewport={"width": 320, "height": 650}, locale="de-DE")
    persist.route("https://mystery.test/**", lambda route: route.fulfill(
        content_type="text/html; charset=utf-8",
        body=source if route.request.url.endswith("game") else
            Path(__file__).with_name("spielprobe.html").read_text(encoding="utf-8"),
    ))
    persist.goto("https://mystery.test/game")
    persist.locator("#kids button").first.click()
    answer = persist.evaluate("stories.kids.de.scenes[0].answer")
    persist.locator("#options button").nth(answer).click()
    persist.reload()
    persist.get_by_role("button", name="Fortsetzen").click()
    assert persist.locator("#next").is_visible()
    persist.locator("#next").click()
    assert persist.locator("#recap li").count() == 1
    persist.locator("#recap summary").click()
    assert persist.locator("#recap li strong").inner_text() == persist.evaluate(
        "stories.kids.de.scenes[0].heading"
    )
    persist.goto("https://mystery.test/sample")
    assert persist.get_by_role("button", name="Fortsetzen").count() == 0
    persist.goto("https://mystery.test/game")
    persist.get_by_role("button", name="Fortsetzen").click()
    assert persist.locator("#recap li").count() == 1
    assert persist.locator("#next").count() == 0
    print("Resume, clue recap and separate sample storage OK")
    for html, expected in (((root / "spielprobe.html").read_text(encoding="utf-8"), None),
                           (launch_sample, checkout)):
        sample = browser.new_page(viewport={"width": 320, "height": 650}, locale="de-DE")
        sample.on("pageerror", lambda error: errors.append(str(error)))
        sample.set_content(html)
        assert sample.locator("#fantasy, #adults, #checkout-link").count() == 0
        sample.locator("#kids button").first.click()
        assert sample.locator("#checkout-link").count() == 0
        answer = sample.evaluate("stories.kids.de.scenes[0].answer")
        sample.locator("#options button").nth(answer).click()
        sample.locator("#next").click()
        assert sample.locator("#preview-offer h2").inner_text() == "Wie geht es weiter?"
        if expected:
            assert sample.locator("#checkout-link").get_attribute("href") == expected
            sample.locator("#lang").click()
            assert sample.locator("#checkout-link").inner_text() == "See the full edition"
            assert sample.locator("#checkout-link").get_attribute("href") == expected
        else:
            assert sample.locator("#checkout-link").count() == 0
        assert sample.evaluate("document.documentElement.scrollWidth") == 320
        sample.close()
    print("Sample offer and conditional checkout verified")
    assert not errors, errors
