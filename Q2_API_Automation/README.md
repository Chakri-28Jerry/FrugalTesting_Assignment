\# Q2 – Cryptographic Replay Testing and Secure API Chaining



\## Project Overview

This project implements a localized secure API server using FastAPI to demonstrate cryptographic authentication, dynamic transaction creation, SHA-256 hash chaining, and replay attack prevention.



\## Technologies Used

\- Python 3

\- FastAPI

\- Uvicorn

\- Requests

\- HMAC-SHA512

\- SHA-256

\- Pytest



\## Project Structure



```text

Q2\_API\_Automation/

│

├── server.py

├── security.py

├── test\_api.py

├── requirements.txt

├── README.md

└── test\_results.json

```



\## Installation



Activate the virtual environment and install dependencies:



```bash

pip install -r requirements.txt

```



\## Start the API Server



```bash

uvicorn server:app --host 127.0.0.1 --port 8001

```



\## Execute Tests



Open another terminal and run:



```bash

python test\_api.py

```



\## Security Features



1\. Dynamic transaction ID generation through POST.

2\. Server-generated cryptographic challenge token.

3\. Server timestamp and salt sequence extraction.

4\. HMAC-SHA512 request authentication.

5\. Authenticated PUT transaction updates.

6\. SHA-256 hash-chain generation.

7\. Replay attack detection and rejection.

8\. HTTP 409 response for duplicate requests.

9\. Replay request timing measurement against the 150 ms requirement.



\## Test Results



Latest execution:



\- Dynamic Transaction Creation: PASS

\- HMAC-SHA512 Generation: PASS

\- Authenticated PUT Request: PASS

\- Replay Timing: PASS

\- Replay Attack Detection: PASS



Total: 5 tests  

Passed: 5  

Failed: 0



Overall Status: PASS



\## Conclusion



The localized mock API successfully demonstrates cryptographic request authentication, transaction chaining, and duplicate-request rejection through replay protection.

