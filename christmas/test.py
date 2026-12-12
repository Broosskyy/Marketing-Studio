"""Play all stories at narrow width and verify reading and hint behavior."""
from pathlib import Path
from playwright.sync_api import sync_playwright

source = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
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
                answer = page.evaluate(f"stories.{edition}.{language}.scenes[{step}].answer")
                page.locator("summary").click()
                assert page.locator("details").get_attribute("open") is not None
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
    assert not errors, errors
