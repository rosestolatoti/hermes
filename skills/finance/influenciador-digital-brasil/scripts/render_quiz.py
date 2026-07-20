#!/usr/bin/env python3
"""Render quiz HTML slides to 1080×1350 PNG via Playwright.
Usage: python3 render_quiz.py [slide1.html slide2.html ...]
Output: slide_1.png, slide_2.png, ... in the HTML directory.
Requires: playwright installed (pip install playwright && playwright install chromium)
"""

import http.server
import socketserver
import threading
import time
import os
import sys

PORT = 8777  # use a different port if 8777 is taken

def serve(html_dir):
    """Start HTTP server in daemon thread — Playwright needs HTTP, file:// is blocked."""
    os.chdir(html_dir)
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()

def render(html_files):
    html_dir = os.path.dirname(os.path.abspath(html_files[0]))
    
    # Start server
    t = threading.Thread(target=serve, args=(html_dir,), daemon=True)
    t.start()
    time.sleep(1)
    
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for i, html_file in enumerate(html_files):
            basename = os.path.basename(html_file)
            page = browser.new_page(viewport={"width": 1080, "height": 1350})
            url = "http://localhost:{}/{}".format(PORT, basename)
            page.goto(url, wait_until="networkidle", timeout=15000)
            
            out_name = "slide_{}.png".format(i + 1)
            out_path = os.path.join(html_dir, out_name)
            page.screenshot(path=out_path, full_page=False)
            page.close()
            print("OK: {}".format(out_name))
        browser.close()
    print("DONE — {} slides rendered".format(len(html_files)))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 render_quiz.py slide1.html slide2.html ...")
        sys.exit(1)
    render(sys.argv[1:])