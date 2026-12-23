import asyncio, ipaddress, socket, sys
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

def public(url):
    try:
        host = urlparse(url).hostname
        return all(ipaddress.ip_address(i[4][0]).is_global for i in socket.getaddrinfo(host, None))
    except (OSError, ValueError, TypeError):
        return False

def render_text(url):
    """Open the page in a hidden browser so JavaScript content loads."""
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.route("**/*", lambda r: r.continue_() if public(r.request.url) else r.abort())
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(5000)
            return " ".join(page.inner_text("body").split())
        finally:
            browser.close()
