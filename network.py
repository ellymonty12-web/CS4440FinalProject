
# network.py

import json


def send_message(connection, message):
    """Send a JSON message through a socket."""

    data = json.dumps(message) + "\n"
    connection.sendall(data.encode("utf-8"))


def receive_messages(connection):
    """Receive newline-delimited JSON messages."""

    with connection.makefile(
        "r",
        encoding="utf-8"
    ) as stream:

        for line in stream:

            try:
                message = json.loads(line)

                if isinstance(message, dict):
                    yield message

            except json.JSONDecodeError:
                continue
