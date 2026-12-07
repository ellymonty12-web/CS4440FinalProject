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
    PADDLE_SPEED,
    PADDLE_WIDTH,
    PADDLE_HEIGHT,
    LEFT_PADDLE_X,
    RIGHT_PADDLE_X,
    BALL_RADIUS
)

# Server address can be supplied from the command line.
SERVER_IP = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"

# Thread-safe queue for messages received from the server.
messages = queue.Queue()

# Connect to the server.
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, SERVER_PORT))

# Set up the Turtle window.
screen = turtle.Screen()
screen.title("Multiplayer Pong Prototype")
screen.bgcolor("black")
screen.setup(width=WIDTH, height=HEIGHT)
screen.tracer(0)

# Create a paddle.
def create_paddle(x, color):
    """Create a paddle using the shared configuration settings from config.py."""

    paddle = turtle.Turtle()
    paddle.speed(0)
    paddle.shape("square")
    paddle.color(color)

    # Scale default 20x20 square shape to the desired paddle dimensions using the PADDLE_WIDTH and PADDLE_HEIGHT from config.py.
    paddle.shapesize(
        stretch_wid=PADDLE_HEIGHT / 20, 
        stretch_len=PADDLE_WIDTH / 20
    )
    
    paddle.penup()
    paddle.goto(x, 0)
    return paddle


left_paddle = create_paddle(-350, "white")
right_paddle = create_paddle(350, "cyan")

# Create a ball.
ball = turtle.Turtle()
ball.speed(0)
ball.shape("circle")
ball.color("white")
ball.penup()

# Scale the ball's size based on the BALL_RADIUS from config.py.
ball.shapesize(stretch_wid=BALL_RADIUS / 10, stretch_len=BALL_RADIUS / 10)

# Wait for the server to send the initial ball position before displaying it.
ball.hideturtle()

# Display connection information.
status = turtle.Turtle()
status.hideturtle()
status.color("white")
status.penup()
status.goto(0, 250)

player_id = None
running = True


def receive_messages():
    """Receive network messages in a background thread."""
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


def send_move(direction):
    """Send a movement command to the server."""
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


def update_screen():
    """Process received messages on Turtle's main thread."""
    global player_id, running

    while not messages.empty():
        message = messages.get()

        if message.get("type") == "welcome":
            player_id = message["player"]

            status.clear()
            status.write(
                f"You are Player {player_id}",
                align="center",
                font=("Arial", 16, "normal")
            )

        elif message.get("type") == "state":

            # Update paddle positions.
            paddles = message["paddles"]

            left_paddle.sety(paddles["1"])
            right_paddle.sety(paddles["2"])

            # Update ball using the ball position from the server.
            ball_state = message.get("ball") # Retrieve the ball's position from the server message

            # Only update the ball's position if the server has sent a valid ball state.
            if ball_state is not None:
                ball.goto(ball_state["x"], ball_state["y"])
                ball.showturtle()   # Show the ball only after receiving its position from the server

        elif message.get("type") == "error":
            status.clear()
            status.write(
                message.get("message", "Server error"),
                align="center",
                font=("Arial", 16, "normal")
            )
            running = False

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


def close_game():
    """Close the connection and Turtle window."""
    global running
    running = False

    try:
        client.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass

    client.close()
    screen.bye()


# Register keyboard controls.
screen.listen()

screen.onkeypress(move_up, "w")
screen.onkeypress(move_down, "s")

screen.onkeypress(move_up, "Up")
screen.onkeypress(move_down, "Down")

# Close with Escape.
screen.onkey(close_game, "Escape")

# Start the network receiver.
receiver = threading.Thread(
    target=receive_messages,
    daemon=True
)
receiver.start()

# Start the graphical update loop.
update_screen()

screen.mainloop()
