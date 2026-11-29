"""Open Swagger UI, send one prediction with "Try it out", and screenshot the 200 response.

Usage: python scripts/docs_screenshot.py http://localhost:8000/docs evidence/docs-200.png
"""
import sys

from playwright.sync_api import expect, sync_playwright

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/docs"
out = sys.argv[2] if len(sys.argv) > 2 else "evidence/docs-200.png"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 1000})
    page.goto(url, wait_until="networkidle")

    op = page.locator("#operations-default-predict_api_v1_predictions_post")
    op.locator(".opblock-summary").first.click()
    op.get_by_role("button", name="Try it out").click()
    op.get_by_role("button", name="Execute").click()

    status = op.locator(".live-responses-table .response-col_status").first
    expect(status).to_contain_text("200", timeout=20000)
    body = op.locator(".live-responses-table .response-col_description pre").first.inner_text()

    # Collapse nothing else; scroll so the request and the 200 response are both on screen
    op.locator(".live-responses-table").scroll_into_view_if_needed()
    page.screenshot(path=out, full_page=True)
    print(f"Response {status.inner_text().strip()}: {body}")
    browser.close()
