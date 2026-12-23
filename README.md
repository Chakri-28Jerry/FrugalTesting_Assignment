\# Frugal Testing – AI-Native Software Engineer Intern Assignment







\## Project Overview



This repository contains my solutions for the Frugal Testing AI-Native Software Engineer Intern assignment.



The assignment demonstrates practical skills in browser automation, API security testing, Shadow DOM automation, accessibility testing, Python development, and software quality engineering.



\## Project Structure



```text

FrugalTesting\_Assignment/

│

├── Q1\_Canvas\_Automation/

│   ├── app.py

│   ├── canvas.html

│   ├── test\_canvas.py

│   ├── websocket\_handler.py

│   ├── websocket\_logs.txt

│   ├── test\_results.json

│   ├── requirements.txt

│   └── README.md

│

├── Q2\_API\_Automation/

│   ├── server.py

│   ├── security.py

│   ├── test\_api.py

│   ├── test\_results.json

│   ├── requirements.txt

│   └── README.md

│

├── Q3\_Shadow\_DOM/

│   ├── shadow\_dom.py

│   ├── shadow\_test.html

│   ├── accessibility.py

│   ├── system\_prompt.md

│   ├── test\_results.json

│   ├── requirements.txt

│   └── README.md

│

└── README.md

```



\## Q1 – Canvas Automation



\*\*Objective:\*\* Automate and validate interactions with an HTML Canvas application.



\*\*Key Features:\*\*

\- Canvas element and dimension validation.

\- Pixel detection and coordinate verification.

\- Hover, drag, and click interaction testing.

\- Coordinate drift validation.

\- Corrupted state rejection.

\- Fibonacci-based retry delays.

\- Circuit breaker behavior validation.



\*\*Technology:\*\* Python, HTML, JavaScript, WebSocket, Pytest.



\*\*Test Result:\*\* 9 tests passed, 0 failed.



\## Q2 – API Automation and Replay Attack Testing



\*\*Objective:\*\* Validate API authentication, transaction integrity, and replay attack prevention.



\*\*Key Features:\*\*

\- Dynamic transaction creation.

\- HMAC-SHA512 request authentication.

\- Timestamp and salt-based request validation.

\- Authenticated PUT requests.

\- Replay attack detection.

\- SHA-256 hash-chain transaction integrity.



\*\*Technology:\*\* Python, FastAPI, REST API, HMAC-SHA512, SHA-256.



\*\*Test Result:\*\* 5 tests passed, 0 failed.



\## Q3 – Shadow DOM and Accessibility Testing



\*\*Objective:\*\* Automate nested Shadow DOM interactions and validate accessibility.



\*\*Key Features:\*\*

\- Recursive nested Shadow DOM traversal.

\- Accessible element identification.

\- Avoidance of dynamic CSS selectors.

\- ARIA role and accessible-name validation.

\- Accessible button interaction.

\- ARIA live-region verification.

\- Browser accessibility tree inspection.



\*\*Technology:\*\* Python, Playwright, Chromium, JavaScript, ARIA.



\*\*Test Result:\*\* All implemented test checks passed.



\## Setup and Execution



\### Prerequisites



\- Python 3.10 or later

\- pip

\- Git

\- Google Chrome or Chromium (for browser automation)



\### Q1 – Run Canvas Automation



```powershell

cd Q1\_Canvas\_Automation

pip install -r requirements.txt

python test\_canvas.py

```



\### Q2 – Run API Automation



Open two PowerShell terminals.



Terminal 1 – Start the API server:



```powershell

cd Q2\_API\_Automation

pip install -r requirements.txt

python server.py

```



Terminal 2 – Execute API tests:



```powershell

cd Q2\_API\_Automation

python test\_api.py

```



\### Q3 – Run Shadow DOM Testing



```powershell

cd Q3\_Shadow\_DOM

pip install -r requirements.txt

playwright install chromium

python shadow\_dom.py

python accessibility.py

```



\## Test Results



Each project includes a `test\_results.json` file containing its recorded test results.



| Project | Description | Result |

|---|---|---|

| Q1 | Canvas Automation | 9 Passed |

| Q2 | API Replay Attack Testing | 5 Passed |

| Q3 | Shadow DOM and Accessibility | All implemented checks passed |





