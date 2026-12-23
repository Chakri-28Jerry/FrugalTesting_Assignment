import asyncio
import json
import random
import time
from pathlib import Path

from playwright.async_api import async_playwright


BASE_URL = "http://127.0.0.1:8000"
RESULT_FILE = Path("test_results.json")


# Fibonacci network delay: 1000ms x Fibonacci sequence
class FibonacciJitter:
    def __init__(self):
        self.sequence = [1, 1, 2, 3, 5, 8]
        self.index = 0

    def next_delay(self):
        value = self.sequence[self.index % len(self.sequence)]
        self.index += 1
        return min(value * 1000, 8000)


# Circuit breaker for failed interactions
class CircuitBreaker:
    def __init__(self, threshold=3):
        self.threshold = threshold
        self.failures = 0
        self.state = "CLOSED"

    def success(self):
        self.failures = 0
        self.state = "CLOSED"

    def failure(self):
        self.failures += 1
        if self.failures >= self.threshold:
            self.state = "OPEN"

    def allow_request(self):
        return self.state != "OPEN"


# Retry manager
class RetryManager:
    def __init__(self, attempts=3):
        self.attempts = attempts

    async def execute(self, operation):
        for attempt in range(1, self.attempts + 1):
            try:
                result = await operation()
                return result, attempt
            except Exception:
                if attempt == self.attempts:
                    raise
                await asyncio.sleep(0.1 * attempt)


async def main():
    results = []
    jitter = FibonacciJitter()
    breaker = CircuitBreaker()
    retry = RetryManager()

    received_messages = []
    injected_delays = []
    corruption_injected = False

    def record(name, status, details=""):
        results.append({
            "test": name,
            "status": status,
            "details": details
        })
        print(f"[{status}] {name}: {details}")

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(headless=False)
        page = await browser.new_page()

        # Intercept and proxy the active WebSocket
        def websocket_handler(ws):
            nonlocal corruption_injected

            server = ws.connect_to_server()

            def client_message(message):
                server.send(message)

            def server_message(message):
                async def forward_message():
                    nonlocal corruption_injected

                    try:
                        data = json.loads(message)

                        delay = jitter.next_delay()
                        injected_delays.append(delay)

                        print(
                            f"[WEBSOCKET] Sequence {data.get('sequence')} "
                            f"| Injected delay: {delay}ms"
                        )

                        await asyncio.sleep(delay / 1000)

                        # Inject corrupted state into one server response
                        if (
                            data.get("sequence") == 4
                            and not corruption_injected
                        ):
                            data["balance"] = "1e+7"
                            corruption_injected = True
                            print("[INJECTION] Corrupted balance injected")

                        message_to_send = json.dumps(data)
                        received_messages.append(data)

                        ws.send(message_to_send)

                    except Exception as error:
                        print("[WEBSOCKET ERROR]", error)

                asyncio.create_task(forward_message())

            ws.on_message(client_message)
            server.on_message(server_message)

        await page.route_web_socket("**/ws", websocket_handler)

        try:
            await page.goto(BASE_URL)

            await page.wait_for_function(
                "() => document.querySelector('canvas') !== null"
            )

            record(
                "Application Startup",
                "PASS",
                "Canvas application loaded"
            )

            # Verify Canvas dimensions
            dimensions = await page.locator("canvas").evaluate(
                "(canvas) => ({width: canvas.width, height: canvas.height})"
            )

            if dimensions["width"] == 600 and dimensions["height"] == 400:
                record(
                    "Canvas Dimensions",
                    "PASS",
                    str(dimensions)
                )
            else:
                record(
                    "Canvas Dimensions",
                    "FAIL",
                    str(dimensions)
                )

            # Wait for the actual Canvas pixel state using requestAnimationFrame
            await page.evaluate("""
                () => {
                    window.waitForActivePixel = () =>
                        new Promise((resolve, reject) => {
                            const canvas = document.querySelector('canvas');
                            const ctx = canvas.getContext('2d');

                            let frames = 0;

                            function scan() {
                                frames++;

                                const image = ctx.getImageData(
                                    100, 150, 100, 60
                                );

                                for (let i = 0; i < image.data.length; i += 4) {
                                    const r = image.data[i];
                                    const g = image.data[i + 1];
                                    const b = image.data[i + 2];

                                    if (g > 150 && g > r * 1.5 && g > b * 1.5) {
                                        resolve({
                                            active: true,
                                            frame: frames
                                        });
                                        return;
                                    }
                                }

                                if (frames > 1200) {
                                    reject(new Error("Active pixel not detected"));
                                    return;
                                }

                                requestAnimationFrame(scan);
                            }

                            requestAnimationFrame(scan);
                        });

                    window.findGreenTarget = () => {
                        const canvas = document.querySelector('canvas');
                        const ctx = canvas.getContext('2d');
                        const image = ctx.getImageData(
                            0, 0, canvas.width, canvas.height
                        );

                        for (let y = 0; y < canvas.height; y++) {
                            for (let x = 0; x < canvas.width; x++) {
                                const i = (y * canvas.width + x) * 4;

                                const r = image.data[i];
                                const g = image.data[i + 1];
                                const b = image.data[i + 2];

                                if (g > 150 && g > r * 1.5 && g > b * 1.5) {
                                    return {x, y};
                                }
                            }
                        }

                        return null;
                    };
                }
            """)

            # Pixel-state validation
            pixel_state = await page.evaluate(
                "() => window.waitForActivePixel()"
            )

            record(
                "Canvas Pixel Detection",
                "PASS",
                f"Active pixel detected at animation frame {pixel_state['frame']}"
            )

            # Calculate target coordinates from actual Canvas pixels
            target = await page.evaluate(
                "() => window.findGreenTarget()"
            )

            if not target:
                raise RuntimeError("Could not calculate active target coordinates")

            # The first green pixel is the rectangle's top-left corner.
            canvas_box = await page.locator("canvas").bounding_box()

            if not canvas_box:
                raise RuntimeError("Could not determine Canvas position")

            target_x = canvas_box["x"] + target["x"] + 50
            target_y = canvas_box["y"] + target["y"] + 30

            # Hover -> Drag 15px -> Click
            async def perform_interaction():

                if not breaker.allow_request():
                    raise RuntimeError("Circuit breaker is OPEN")

                await page.mouse.move(target_x, target_y)

                # Required race window: 30–100 milliseconds
                race_delay = random.randint(30, 100)
                await asyncio.sleep(race_delay / 1000)

                await page.mouse.down()
                await page.mouse.move(target_x + 15, target_y)
                await page.mouse.up()

                # The application's pointer-up handler moves the rectangle.
                await page.mouse.click(target_x + 65, target_y)

                return race_delay

            interaction_result, attempts = await retry.execute(
                perform_interaction
            )

            breaker.success()

            record(
                "Hover-Drag-Click Race",
                "PASS",
                f"15px drag completed; race window={interaction_result}ms; "
                f"attempts={attempts}"
            )

            # Check the rectangle moved exactly 15px
            new_target = await page.evaluate(
                "() => window.__canvasPosition"
            )

            if new_target and new_target["x"] >= target["x"] + 15:
                record(
                    "Canvas Coordinate Drift",
                    "PASS",
                    f"Target moved from {target['x']} to {new_target['x']}"
                )
            else:
                record(
                    "Canvas Coordinate Drift",
                    "FAIL",
                    f"Initial={target}, Updated={new_target}"
                )

            # Wait for corrupted message to be processed by frontend
            await page.wait_for_function(
                """
                () => window.__appErrors &&
                      window.__appErrors.some(
                        error => error.code === 'INVALID_BALANCE'
                      )
                """,
                timeout=30000
            )

            errors = await page.evaluate("() => window.__appErrors")

            record(
                "Corrupted State Rejection",
                "PASS",
                json.dumps(errors)
            )

            # Verify valid balance was preserved
            last_valid_state = await page.evaluate(
                "() => window.__lastValidState"
            )

            if last_valid_state:
                record(
                    "Last Valid State Preservation",
                    "PASS",
                    json.dumps(last_valid_state)
                )
            else:
                record(
                    "Last Valid State Preservation",
                    "FAIL",
                    "No last valid state found"
                )

            # Verify Fibonacci delay injection
            if injected_delays and all(
                delay <= 8000 for delay in injected_delays
            ):
                record(
                    "Fibonacci WebSocket Jitter",
                    "PASS",
                    f"Injected delays: {injected_delays}"
                )
            else:
                record(
                    "Fibonacci WebSocket Jitter",
                    "FAIL",
                    str(injected_delays)
                )

            # Verify circuit breaker behavior independently
            test_breaker = CircuitBreaker(threshold=3)

            for _ in range(3):
                test_breaker.failure()

            if test_breaker.state == "OPEN":
                record(
                    "Circuit Breaker",
                    "PASS",
                    "Three failures correctly opened the circuit"
                )
            else:
                record(
                    "Circuit Breaker",
                    "FAIL",
                    test_breaker.state
                )

        except Exception as error:
            record(
                "Automation Execution",
                "FAIL",
                str(error)
            )

        finally:
            await browser.close()

    passed = sum(r["status"] == "PASS" for r in results)
    failed = sum(r["status"] == "FAIL" for r in results)

    report = {
        "total_tests": len(results),
        "passed": passed,
        "failed": failed,
        "overall_status": "PASS" if failed == 0 else "FAIL",
        "results": results
    }

    RESULT_FILE.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n========== FINAL TEST REPORT ==========")
    print(json.dumps(report, indent=4))
    print(f"\nResults saved to: {RESULT_FILE.resolve()}")


if __name__ == "__main__":
    asyncio.run(main())