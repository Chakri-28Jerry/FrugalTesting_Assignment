\# Q3 – Nested Shadow DOM and Accessibility Tree Testing



\## Overview

This project demonstrates resilient automation of deeply nested Shadow DOM elements and accessibility-tree inspection.



The test application contains three nested Web Components with open Shadow DOM roots. CSS class names are randomly generated to simulate dynamic and obfuscated classes.



\## Technologies

\- Python

\- Playwright

\- Chromium

\- JavaScript

\- Chrome DevTools Protocol (CDP)

\- ARIA accessibility attributes



\## Project Files

\- `shadow\_test.html` – Test page containing nested Shadow DOM components.

\- `shadow\_dom.py` – Recursively traverses open Shadow DOM roots and locates the accessible button.

\- `accessibility.py` – Inspects Chromium's accessibility tree using CDP.

\- `system\_prompt.md` – Accessibility-driven automation system prompt.

\- `requirements.txt` – Python dependencies.

\- `README.md` – Project documentation.



\## Implementation

The Shadow DOM locator recursively explores accessible open shadow roots. It identifies the target using semantic attributes:



\- Role: `button`

\- Accessible name: `commit`

\- State: `aria-pressed`



The locator does not depend on dynamically generated CSS classes.



The accessibility inspection script uses Chromium CDP's `Accessibility.getFullAXTree` command to retrieve browser accessibility information.



\*\*Note:\*\* Chromium CDP provides a browser-level accessibility tree. It is not a direct capture of the Windows OS accessibility tree or Firefox's `nsIAccessible` API.



\## How to Run



Install dependencies:



```bash

pip install -r requirements.txt

python -m playwright install chromium

```



Run the Shadow DOM test:



```bash

python shadow\_dom.py

```



Inspect the accessibility tree:



```bash

python accessibility.py

```



\## Test Results



Shadow DOM testing:

\- Nested Shadow DOM element located – PASS

\- Dynamic CSS classes avoided – PASS

\- Accessible control activated – PASS

\- ARIA live region updated – PASS



Accessibility inspection:

\- Accessibility tree retrieved – PASS

\- Button role identified – PASS

\- Accessible name identified – PASS

\- Status region identified – PASS



\## Conclusion

The implementation demonstrates reliable target identification inside nested open Shadow DOM roots without depending on unstable CSS class names. It also demonstrates browser accessibility-tree inspection and ARIA-based state verification.

