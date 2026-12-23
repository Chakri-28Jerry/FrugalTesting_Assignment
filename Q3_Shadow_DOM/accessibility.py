from pathlib import Path
from playwright.sync_api import sync_playwright

HTML_FILE = Path(__file__).with_name("shadow_test.html")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(HTML_FILE.resolve().as_uri())

        cdp = page.context.new_cdp_session(page)

        cdp.send("Accessibility.enable")

        tree = cdp.send("Accessibility.getFullAXTree")

        print("\n===== ACCESSIBILITY TREE =====")

        for node in tree["nodes"]:
            if node.get("ignored"):
                continue

            role = node.get("role", {}).get("value", "")
            name = node.get("name", {}).get("value", "")

            if role:
                print({
                    "role": role,
                    "accessible_name": name
                })

        print("\n[PASS] Accessibility tree inspected")

        cdp.detach()
        browser.close()


if __name__ == "__main__":
    main()