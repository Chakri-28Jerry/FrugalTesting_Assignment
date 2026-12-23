import json
import time
import logging

logging.basicConfig(
    filename="websocket_logs.txt",
    level=logging.INFO,
    format="%(asctime)s - %(message)s"
)


class WebSocketMonitor:

    def __init__(self):
        self.messages = []
        self.start_time = time.time()

    def capture(self, message):

        try:
            data = json.loads(message)

            record = {
                "sequence": data.get("sequence"),
                "balance": data.get("balance"),
                "active": data.get("active"),
                "arrival_time": time.time()
            }

            self.messages.append(record)

            logging.info(record)

            print("WebSocket Message:", record)

        except json.JSONDecodeError:
            logging.error("Invalid WebSocket JSON received")

    def get_messages(self):
        return self.messages

    def get_message_count(self):
        return len(self.messages)