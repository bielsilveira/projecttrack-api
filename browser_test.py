"""Teste integrado com Edge e SQLite temporário."""
import logging
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright, expect
from werkzeug.serving import make_server
from app import create_app

logging.getLogger("werkzeug").setLevel(logging.ERROR)
root = Path(__file__).resolve().parent.parent
base = "http://127.0.0.1:5000"
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    server = make_server("127.0.0.1", 5000, create_app(Path(tmp)/"test.db"))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(channel="msedge")
    page = browser.new_page()
    page.set_default_timeout(4500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(base + "/docs/")
    page.wait_for_selector(".opblock")
    routes = [("post", "/", 201), ("get", "/", 200), ("get", "/summary", 200),
              ("get", "/focus", 200), ("get", "/{id}", 200),
              ("put", "/{id}", 200), ("delete", "/{id}", 204)]
    for method, path, code in routes:
        block = page.locator(".opblock-" + method).filter(
            has=page.locator('[data-path="/projects' + path + '"]'))
        block.locator(".opblock-summary").click()
        block.locator(".try-out__btn").click()
        if "{id}" in path:
            block.locator('tr[data-param-name="id"] input').fill("1")
        with page.expect_response(lambda r: r.request.method == method.upper()
                                  and r.url == base + "/projects" + path.replace("{id}", "1")) as result:
            block.locator(".execute").click()
        print("Swagger", method, path, result.value.status)
        assert result.value.status == code, result.value.text()
    seen = set()
    page.on("response", lambda r: seen.add((r.request.method.lower(), r.url.split("/projects")[-1], r.status)))
    page.on("dialog", lambda d: d.accept())
    page.goto((root / "projecttrack-front" / "index.html").as_uri())
    assert page.url.startswith("file:")
    expect(page.locator("#total")).to_have_text("0")
    page.click("#new")
    page.fill("[name=title]", "Estudo")
    page.fill("[name=deadline]", "2020-01-01")
    page.click("#save")
    expect(page.locator("#late")).to_have_text("1")
    page.reload()
    expect(page.locator("article h2")).to_have_text("Estudo")
    page.fill("#search", "outro")
    expect(page.locator("article")).to_have_count(0)
    page.fill("#search", "")
    page.select_option("#filter", "Concluído")
    expect(page.locator("article")).to_have_count(0)
    page.select_option("#filter", "")
    with page.expect_response(base + "/projects/focus"):
        page.click("#focus")
    page.click("footer button:first-child")
    page.select_option("[name=status]", "Concluído")
    page.click("#save")
    expect(page.locator("#done")).to_have_text("1")
    expect(page.locator("article")).to_have_count(0)
    page.click("#focus")
    page.click(".delete")
    expect(page.locator("#total")).to_have_text("0")
    print("file://", seen, errors)
    assert not errors
    for method, path, code in routes:
        assert (method, path.replace("{id}", "2"), code) in seen
    browser.close()
    server.shutdown()

