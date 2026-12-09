
# client.py

import socket
import threading
import json
import queue
import sys
import turtle

from config import (
    SERVER_PORT,
    WIDTH,
    HEIGHT,
    PADDLE_SPEED
)

# Server address.
# Use localhost if no address is provided.
SERVER_IP = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "127.0.0.1"
)

# Server port.
# Use the default port from config.py if none is provided.
try:
    PORT = (
        int(sys.argv[2])
        if len(sys.argv) > 2
        else SERVER_PORT
    )

    # Validate the port number.
    if not 1 <= PORT <= 65535:
        raise ValueError

except ValueError:
    print("Invalid port. Enter a number from 1 to 65535.")
    sys.exit(1)


# Message queue
messages = queue.Queue()

# Create an IPv4 TCP socket.
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    print(f"Connecting to {SERVER_IP}:{PORT}...")

    # Limit the time spent attempting to connect.
    client.settimeout(10.0)

    client.connect((SERVER_IP, PORT))

    # Restore normal blocking socket operations.
    client.settimeout(None)

    print("Connected to server.")

except OSError as error:
    print(f"Unable to connect to the server: {error}")
    client.close()
    sys.exit(1)


# Create game window
screen = turtle.Screen()
screen.title("Pong Arena - Multiplayer")
screen.bgcolor("black")
screen.setup(width=WIDTH, height=HEIGHT)
screen.tracer(0)


# Create paddles
def create_paddle(x, color):

    paddle = turtle.Turtle()
    paddle.speed(0)
    paddle.shape("square")
    paddle.color(color)
    paddle.shapesize(stretch_wid=5, stretch_len=1)
    paddle.penup()
    paddle.goto(x, 0)

    return paddle


left_paddle = create_paddle(-350, "white")
right_paddle = create_paddle(350, "cyan")


# Create yellow ball
ball = turtle.Turtle()
ball.speed(0)
ball.shape("circle")
ball.color("yellow")
ball.penup()
ball.goto(0, 0)
ball.shapesize(1.5, 1.5)
ball.showturtle()


# Status display
status = turtle.Turtle()
status.hideturtle()
status.color("white")
status.penup()
status.goto(0, 250)


# Scoreboard display.
scoreboard = turtle.Turtle()
scoreboard.hideturtle()
scoreboard.speed(0)
scoreboard.color("white")
scoreboard.penup()
scoreboard.goto(0, 195)

# Store the last displayed scores.
displayed_scores = None

# Match result display.
result_display = turtle.Turtle()
result_display.hideturtle()
result_display.speed(0)
result_display.color("yellow")
result_display.penup()
result_display.goto(0, 60)

# Store the last displayed winner.
displayed_winner = None


# Center line
center_line = turtle.Turtle()
center_line.hideturtle()
center_line.color("gray")
center_line.penup()
center_line.goto(0, 280)
center_line.setheading(270)

for _ in range(28):
    center_line.pendown()
    center_line.forward(10)
    center_line.penup()
    center_line.forward(10)


player_id = None
running = True


# Receive messages
def receive_messages():

    try:
        with client.makefile("r", encoding="utf-8") as stream:

            for line in stream:

                try:
                    message = json.loads(line)
                    messages.put(message)

                except json.JSONDecodeError:
                    continue

    except (OSError, ValueError):
        pass

    finally:
        messages.put({"type": "disconnected"})


# Send paddle movement
def send_move(direction):

    if not running or player_id is None:
        return

    message = {
        "type": "move",
        "direction": direction
    }

    try:
        data = json.dumps(message) + "\n"
        client.sendall(data.encode("utf-8"))

    except OSError:
        messages.put({"type": "disconnected"})


def move_up():
    send_move("up")


def move_down():
    send_move("down")


# Update scoreboard
def update_scoreboard(scores):
    """Display the scores received from the server."""

    global displayed_scores

    # Only redraw the scoreboard when the scores change.
    if scores == displayed_scores:
        return

    scoreboard.clear()  # Clear the previous score display.

    # Display the updated scores in the format "Left: X     Right: Y".
    scoreboard.write(
        f'Left: {scores["1"]}     Right: {scores["2"]}',
        align="center",
        font=("Arial", 24, "bold")
    )

    # Update the displayed scores.
    displayed_scores = scores.copy()


def update_winner(winner):
    """Display the result of a completed match."""

    global displayed_winner

    # Only redraw when the match result changes.
    if winner == displayed_winner:
        return

    # Clear any previous match result.
    result_display.clear()

    if winner is not None:

        # Compare the winner with this client's player ID.
        if winner == player_id:
            result = "YOU WIN!"
        else:
            result = "YOU LOSE!"

        result_display.write(
            result,
            align="center",
            font=("Arial", 32, "bold")
        )

    displayed_winner = winner


# Update game screen
def update_screen():

    global player_id, running

    while not messages.empty():

        message = messages.get()

        # Player connected
        if message.get("type") == "welcome":

            player_id = message["player"]

            status.clear()
            status.write(
                f"You are Player {player_id}",
                align="center",
                font=("Arial", 16, "normal")
            )

        # Receive game state
        elif message.get("type") == "state":

            paddles = message["paddles"]
            ball_data = message.get("ball")
            score_data = message.get("scores")

            # Update the scoreboard.
            if score_data is not None:
                update_scoreboard(score_data)

            # Display the match result.
            update_winner(message.get("winner"))

            # Update paddles
            left_paddle.sety(paddles["1"])
            right_paddle.sety(paddles["2"])

            # Update ball
            if ball_data is not None:

                ball.goto(
                    ball_data["x"],
                    ball_data["y"]
                )

                ball.showturtle()

        # Server error
        elif message.get("type") == "error":

            status.clear()
            status.write(
                message.get("message", "Server error"),
                align="center",
                font=("Arial", 16, "normal")
            )

            running = False

        # Disconnected
        elif message.get("type") == "disconnected":

            status.clear()
            status.write(
                "Disconnected from server",
                align="center",
                font=("Arial", 16, "normal")
            )

            running = False

    screen.update()

    if running:
        screen.ontimer(update_screen, 30)


# Close game
def close_game():

    global running
    running = False

    try:
        client.shutdown(socket.SHUT_RDWR)

    except OSError:
        pass

    client.close()
    screen.bye()


# Keyboard controls
screen.listen()

screen.onkeypress(move_up, "w")
screen.onkeypress(move_down, "s")

screen.onkeypress(move_up, "Up")
screen.onkeypress(move_down, "Down")

screen.onkey(close_game, "Escape")


# Start receiver thread
receiver = threading.Thread(
    target=receive_messages,
    daemon=True
)

receiver.start()


# Start screen updates
update_screen()

screen.mainloop()
