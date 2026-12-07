
# server.py

import socket
import threading
import json
import time

# --- Import configuration constants ---
# Importing constants from the config.py file to use in the server code. 
# These constants define various settings for the server, game mechanics, and network communication.
from config import (
    SERVER_HOST,
    SERVER_PORT,
    WIDTH,
    HEIGHT,
    PADDLE_SPEED,
    PADDLE_LIMIT,
    PADDLE_WIDTH,
    PADDLE_HEIGHT,
    LEFT_PADDLE_X,
    RIGHT_PADDLE_X,
    UPDATE_INTERVAL,
    SOCKET_TIMEOUT,
    BALL_START_X,
    BALL_START_Y,
    BALL_RADIUS,
    BALL_SPEED_X,
    BALL_SPEED_Y
)


# --- Shared server data ---
# Stores the vertical position of each paddle.
paddles = {
    "1": 0, # Dictionary key "1" represents Player 1's paddle position (0 = center)
    "2": 0  # Dictionary key "2" represents Player 2's paddle position (0 = center)
}

# Stores the current position of the ball in the game.
ball = {
    "x": BALL_START_X,  # Ball's initial x-coordinate (center of the screen)
    "y": BALL_START_Y,   # Ball's initial y-coordinate (center of the screen)
    "dx": BALL_SPEED_X,  # Ball's initial velocity in the x-direction (units per second)
    "dy": BALL_SPEED_Y   # Ball's initial velocity in the y-direction (units per second)
}

# Stores the sockets of connected players.
clients = {} # Dictionary stores each player's socket connection, keyed by player ID ("1" or "2")

# Protects shared server data.
# Threading lock used to ensure that only one thread can access or modify shared data (paddles and clients) at a time, 
# preventing race conditions and ensuring data integrity.
game_lock = threading.Lock()

# Signals when the server should stop running.
stop_event = threading.Event() # Event used to signal the server to stop running.

# Network communication
# Function to send a JSON message to a client over a socket connection.
# Converts the message to a JSON string, appends a newline character, and sends it over the socket.
def send_message(conn, message):
    """Send a newline-delimited JSON message."""

    data = json.dumps(message) + "\n"
    conn.sendall(data.encode("utf-8"))

# Disconnecting clients
# Function to handle the disconnection of a client.
# Removes the player's socket from the clients dictionary, resets their paddle position, and closes the socket
def disconnect_client(conn, player_id):
    """Remove a disconnected player from the server."""

    removed = False

    # Critical section: ensure that the socket still belongs to the player before removing it.
    with game_lock:
        # Make sure this socket still belongs to the player.
        if clients.get(player_id) is conn:  # Check if the socket connection is still associated with the player ID
            clients.pop(player_id)
            paddles[player_id] = 0
            removed = True

    try:
        # Shutdown the socket to prevent further communication.
        conn.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass

    conn.close()

    if removed:
        print(f"Player {player_id} disconnected.")


# Broadcasting game state
# Function to broadcast the current game state (paddle positions) to all connected clients.
def broadcast_state():
    """Send the current game state to every client."""

    # Create a consistent snapshot of shared data.
    with game_lock:
        state = {
            "type": "state",
            "paddles": paddles.copy(),   # Create a copy of the paddles dictionary to avoid race conditions when sending data to clients
            "ball": ball.copy()         # Create a copy of the ball dictionary to avoid race conditions when sending data to clients
        }

        connections = list(clients.items())

    # Send data after releasing the lock.
    for player_id, conn in connections:
        try:
            send_message(conn, state)

        except OSError:
            disconnect_client(conn, player_id)

# Client thread
# Function to handle incoming movement requests from a connected client.
def handle_client(conn, player_id):
    """Receive movement requests from one player."""

    # Stores incomplete TCP messages.
    buffer = b""

    try:
        while not stop_event.is_set():

            try:
                # Receive data from the client socket.
                # This is a blocking call that waits for incoming data.
                # The socket timeout is set to prevent the server from hanging indefinitely if the client becomes unresponsive.
                data = conn.recv(4096)

            # Handle socket timeout: if no data is received within the specified timeout, continue waiting for data without closing the connection.
            except socket.timeout:
                # No message arrived during this interval.
                # Keep the connection open.
                continue

            if not data:
                # The client closed its connection.
                break

            # Append the received data to the buffer for processing.
            buffer += data

            # Process each complete JSON message.
            while b"\n" in buffer:
                # Split the buffer into a complete line and the remaining buffer.
                line, buffer = buffer.split(b"\n", 1)

                try:
                    message = json.loads(
                        line.decode("utf-8")
                    )

                except (json.JSONDecodeError, UnicodeError):
                    continue

                if not isinstance(message, dict):
                    continue

               # Only process movement messages.
                if message.get("type") != "move":
                    continue

                direction = message.get("direction")

                if direction not in ("up", "down"):
                    continue

                # Update the paddle position based on the received direction.
                # The paddle position is updated by adding or subtracting the PADDLE_SPEED value,
                # ensuring it stays within the defined limits.
                # Critical section.
                with game_lock:

                    # Ignore input from an old connection.
                    if clients.get(player_id) is not conn:
                        return

                    if direction == "up":
                        change = PADDLE_SPEED
                    else:
                        change = -PADDLE_SPEED

                    new_y = paddles[player_id] + change

                    paddles[player_id] = max(
                        -PADDLE_LIMIT,
                        min(PADDLE_LIMIT, new_y)
                    )

    except OSError:
        pass

    finally:
        disconnect_client(conn, player_id)

def check_paddle_collision(previous_x, previous_y):
    """Check if the ball crosses the paddle's front edge.
    Function must be called while game_lock is held to ensure thread safety when accessing shared game state."""

    half_width = PADDLE_WIDTH / 2
    half_height = PADDLE_HEIGHT / 2

    # Calculate ball's center position based on contact with the paddle's front edge.
    left_contact_x = (LEFT_PADDLE_X + half_width + BALL_RADIUS)
    right_contact_x = (RIGHT_PADDLE_X - half_width - BALL_RADIUS)

    # Check collision with the left paddle.
    if (
        ball["dx"] < 0 and  # Ball is moving left
        previous_x >= left_contact_x and  # Ball was previously to the right of the left paddle's front edge
        ball["x"] <= left_contact_x  # Ball is now at or to the left of the left paddle's front edge
    ):
        # Estimate the ball's vertical position at the time of contact
        fraction = (left_contact_x - previous_x) / (ball["x"] - previous_x)
        contact_y = previous_y + (ball["y"] - previous_y) * fraction

        # Check for vertical overlap
        if abs(contact_y - paddles["1"]) <= (half_height + BALL_RADIUS):
            ball["x"] = left_contact_x  # Reset ball's x position to the contact point
            ball["y"] = contact_y  # Reset ball's y position to the contact point
            ball["dx"] = abs(ball["dx"])  # Reverse the horizontal direction of the ball to bounce off the left paddle

    # Check collision with the right paddle.
    elif (
        ball["dx"] > 0 and  # Ball is moving right
        previous_x <= right_contact_x and  # Ball was previously to the left of the right paddle's front edge
        ball["x"] >= right_contact_x  # Ball is now at or to the right of the right paddle's front edge
    ):
        # Estimate the ball's vertical position at the time of contact
        fraction = (right_contact_x - previous_x) / (ball["x"] - previous_x)
        contact_y = previous_y + (ball["y"] - previous_y) * fraction

        # Check for vertical overlap
        if abs(contact_y - paddles["2"]) <= (half_height + BALL_RADIUS):
            ball["x"] = right_contact_x  # Reset ball's x position to the contact point
            ball["y"] = contact_y  # Reset ball's y position to the contact point
            ball["dx"] = -abs(ball["dx"])  # Reverse the horizontal direction of the ball to bounce off the right paddle

# --- Ball update ---
# Function to update the ball's position based on its velocity and the elapsed time since the last update. 
# It also checks for collisions with the boundaries of the game area and resets the ball's position if it goes out of bounds.
def update_ball(delta_time):
    """Update the ball's position and handle wall collisions."""

    # Critical section: ensure that the ball's position is updated safely without interference from other threads.
    # The game_lock is used to synchronize access to the ball's position and velocity, 
    # preventing race conditions when multiple threads attempt to read or modify the ball's state simultaneously.
    with game_lock:

        # Wait until both players are connected before updating the ball's position.
        # If a player disconnects, the ball will reset to the center of the screen until both players are connected again.
        if len(clients) < 2:
            ball["x"] = BALL_START_X
            ball["y"] = BALL_START_Y
            ball["dx"] = BALL_SPEED_X
            ball["dy"] = BALL_SPEED_Y
            return

        # Save ball's position before moving it, to check for paddle collisions after the move.
        previous_x = ball["x"]
        previous_y = ball["y"]

        # Calculate the new position of the ball
        ball["x"] += ball["dx"] * delta_time
        ball["y"] += ball["dy"] * delta_time

        # Calculate the boundaries of the game area based on the window size and ball radius
        x_limit = WIDTH / 2 - BALL_RADIUS
        y_limit = HEIGHT / 2 - BALL_RADIUS

        # Check for paddle collisions after moving the ball
        check_paddle_collision(previous_x, previous_y)

        # Top wall collision
        # If the ball's y-coordinate exceeds the upper boundary of the game area, 
        # it is reset to the boundary and its vertical velocity is reversed to simulate a bounce.
        if ball["y"] >= y_limit:
            ball["y"] = y_limit   # Reset the ball's y-coordinate to the upper boundary of the game area
            ball["dy"] = -abs(ball["dy"])  # Reverse the vertical direction of the ball to bounce off the top wall

        # Bottom wall collision
        # If the ball's y-coordinate goes below the lower boundary of the game area,
        # it is reset to the boundary and its vertical velocity is reversed to simulate a bounce.
        elif ball["y"] <= -y_limit:
            ball["y"] = -y_limit    # Reset the ball's y-coordinate to the lower boundary of the game area
            ball["dy"] = abs(ball["dy"])  # Reverse the vertical direction of the ball to bounce off the bottom wall

        # Temporary ball reset if it goes out of bounds horizontally (left or right)
        # If the ball's x-coordinate goes beyond the left or right boundaries of the game area,
        # it is reset to the center of the screen and its velocity is reset to the initial values.
        if abs(ball["x"]) >= x_limit:
            ball["x"] = BALL_START_X  # Reset the ball's x-coordinate to the center of the screen
            ball["y"] = BALL_START_Y  # Reset the ball's y-coordinate to the center of the screen

# --- Game update thread ---
# Function to update and broadcast the game state at regular intervals.
def game_loop():
    """Update and broadcast the game at regular intervals."""

    previous_time = time.monotonic()  # Record the previous time to calculate the elapsed time for each update.

    while not stop_event.is_set():

        start_time = time.monotonic()   # Record the start time of the update loop to calculate elapsed time for consistent update intervals.

        # Calculate the elapsed time since the last update.
        delta_time = start_time - previous_time
        previous_time = start_time

        # Prevent the ball from moving too far in a single update if the server is running slowly.
        # This ensures that the ball's movement remains consistent and prevents it from "jumping" too far in a single update.
        delta_time = min(delta_time, 0.05) # Limit the maximum delta_time to 50 milliseconds (0.05 seconds) to prevent large jumps in ball position during slow updates.

        # Update the ball's position based on its velocity and the elapsed time since the last update.
        update_ball(delta_time)

        # Send the updated game state to all connected clients.
        broadcast_state()

        # Calculate how much time has elapsed since the start of this update loop iteration.
        elapsed_time = time.monotonic() - start_time

        # Calculate the remaining time until the next update is due.
        remaining_time = UPDATE_INTERVAL - elapsed_time

        # Wait until the next update is due.
        if remaining_time > 0:
            stop_event.wait(remaining_time) # Wait for the remaining time until the next update, allowing for a graceful exit if the stop_event is set during this wait period.

# Main server function
def main():

    # Create a TCP socket for the server to listen for incoming connections.
    server = socket.socket(
        socket.AF_INET,     # Use IPv4 addressing
        socket.SOCK_STREAM  # Use TCP protocol for reliable, connection-oriented communication
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    # Bind the server socket to the specified host and port, and start listening for incoming connections.
    server.bind((SERVER_HOST, SERVER_PORT))
    server.listen(2)

    # Set a timeout for the server socket to prevent it from blocking indefinitely while waiting for new connections.
    # This allows the server to periodically check for the stop_event and exit gracefully if needed.
    server.settimeout(0.5)

    print(f"Server listening on port {SERVER_PORT}")

    # Start the dedicated game update thread.
    # The game_loop function runs in a separate thread to continuously update and broadcast the game state 
    # to all connected clients at regular intervals defined by UPDATE_INTERVAL.
    update_thread = threading.Thread(
        target=game_loop,   # The target function that will be executed in the new thread, responsible for updating and broadcasting the game state.
        name="GameUpdateThread",    # Name of the thread for easier identification in logs or debugging.
        daemon=True                 # The thread is marked as a daemon, meaning it will automatically exit when the main program exits, allowing for graceful shutdown of the server without needing to explicitly join this thread.
    )

    update_thread.start()

    try:
        while not stop_event.is_set():

            try:
                conn, address = server.accept()
            except socket.timeout:
                continue

            conn.settimeout(SOCKET_TIMEOUT)

            # Find an available player slot.
            with game_lock:

                available = [
                    p for p in ("1", "2")
                    if p not in clients
                ]

                player_id = (
                    available[0] if available else None
                )

            # Reject additional players.
            if player_id is None:

                try:
                    send_message(conn, {
                        "type": "error",
                        "message": "Match is full"
                    })

                except OSError:
                    pass

                finally:
                    conn.close()

                continue

            # Send the player's assignment before making
            # the socket available to the game loop.
            try:
                send_message(conn, {
                    "type": "welcome",
                    "player": player_id
                })

            except OSError:
                conn.close()
                continue

            # Register the new player.
            with game_lock:
                clients[player_id] = conn
                paddles[player_id] = 0

            print(
                f"Player {player_id} connected: {address}"
            )

            # Create a thread to receive this player's input.
            thread = threading.Thread(
                target=handle_client,
                args=(conn, player_id),
                name=f"Player{player_id}Thread",
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:
        print("\nServer shutting down.")

    finally:

        # Tell the threads to stop.
        stop_event.set()

        # Copy the remaining client connections.
        with game_lock:
            connections = list(clients.items())

        # Disconnect all remaining players.
        for player_id, conn in connections:
            disconnect_client(conn, player_id)

        server.close()

        update_thread.join(timeout=3)

        print("Server closed.")


if __name__ == "__main__":
    main()
