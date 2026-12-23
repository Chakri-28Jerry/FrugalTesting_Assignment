from pathlib import Path
from playwright.sync_api import sync_playwright

HTML_FILE = Path(__file__).with_name("shadow_test.html")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        page = browser.new_page()

        page.goto(HTML_FILE.resolve().as_uri())

        page.wait_for_selector("outer-component")

        print("\n===== Q3 SHADOW DOM TESTING =====")

        # Traverse nested open Shadow DOM roots.
        result = page.evaluate("""
        () => {
            function findAccessibleControl(root) {
                const controls = root.querySelectorAll(
                    '[role="button"][aria-label="commit"]'
                );

                if (controls.length > 0) {
                    return controls[0];
                }

                for (const element of root.querySelectorAll("*")) {
                    if (element.shadowRoot) {
                        const found = findAccessibleControl(
                            element.shadowRoot
                        );

                        if (found) return found;
                    }
                }

                return null;
            }

            const button = findAccessibleControl(document);

            if (!button) {
                return {
                    found: false,
                    message: "Accessible control not found"
                };
            }

            button.click();

            return {
                found: true,
                role: button.getAttribute("role"),
                accessibleName: button.getAttribute("aria-label"),
                pressed: button.getAttribute("aria-pressed")
            };
        }
        """)

        print("Nested Shadow DOM:", result)

        status = page.locator('[role="status"]').get_attribute(
            "aria-live"
        )

        message = page.locator('[role="status"]').inner_text()

        print("Accessibility live region:", status)
        print("Result:", message)

        assert result["found"] is True
        assert result["pressed"] == "true"
        assert message == "Transaction committed"

        print("\n[PASS] Nested Shadow DOM element located")
        print("[PASS] Dynamic CSS classes avoided")
        print("[PASS] Accessible control activated")
        print("[PASS] ARIA live region updated")

        print("\n===== Q3 TEST PASSED =====")

        page.wait_for_timeout(2000)
        browser.close()


if __name__ == "__main__":
    main()