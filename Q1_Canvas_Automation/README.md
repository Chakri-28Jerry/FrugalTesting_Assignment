\# Dynamic HTML5 Canvas State Drift \& Asynchronous Race Interception



\## 1. Project Overview



This project implements an automated testing platform for dynamic HTML5 Canvas interactions, WebSocket network jitter, race conditions, coordinate drift, and corrupted server-state validation.



\## 2. Technologies Used



\- Python 3.12

\- FastAPI

\- Uvicorn

\- Playwright

\- HTML5 Canvas

\- JavaScript

\- WebSockets

\- JSON



\## 3. Implemented Features



1\. Dynamic HTML5 Canvas rendering using requestAnimationFrame.

2\. WebSocket communication and interception using Playwright.

3\. Fibonacci-based network delay injection.

4\. Pixel-based Canvas state detection.

5\. Automated Hover → Drag 15px → Click interaction.

6\. Canvas coordinate drift verification.

7\. Corrupted balance injection and frontend validation.

8\. Structured exception reporting.

9\. Preservation of the last valid application state.

10\. Circuit breaker state testing.

11\. Automated JSON test report generation.



\## 4. Installation



Install dependencies:



```bash

pip install -r requirements.txt

```



Install the Playwright Chromium browser:



```bash

python -m playwright install chromium

```



\## 5. Run the Application



Start the FastAPI server:



```bash

python app.py

```



Open the application:



http://127.0.0.1:8000



\## 6. Execute Automated Tests



Open another terminal and run:



```bash

python test\_canvas.py

```



\## 7. Test Results



Latest recorded execution:



\- Total tests: 9

\- Passed: 9

\- Failed: 0

\- Overall status: PASS



Detailed results are available in:



`test\_results.json`



\## 8. Project Structure



```text

Q1\_Canvas\_Automation/

│

├── app.py

├── canvas.html

├── test\_canvas.py

├── websocket\_handler.py

├── websocket\_logs.txt

├── test\_results.json

├── requirements.txt

├── README.md

└── Q1\_Canvas\_Automation\_Demo.mp4

```



\## 9. Demo Video



The project demonstration video contains the application execution, source files, automation results, and development workflow.



\## 10. Conclusion



The implementation successfully passed all nine checks in the latest recorded automation execution. The detailed test report is provided separately in JSON format.

