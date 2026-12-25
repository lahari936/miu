from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    for w in (375, 1366):
        page = browser.new_page(viewport={"width": w, "height": 860})
        page.goto(Path("site/index.html").resolve().as_uri())
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.screenshot(path=f"build/site-{w}.png")
        page.fill("input", "<script>test</script>")
        page.press("input", "Enter")
        assert page.locator("li").last.text_content() == "<script>test</script>"
        page.click("#views button:last-child")
        page.wait_for_function("document.querySelector('#shot').naturalWidth>0")
        page.click("header .pill")
        page.wait_for_url("**/download.html")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        print("passed", w)
    browser.close()
