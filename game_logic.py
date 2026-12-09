
# game_logic.py

from config import (
    WIDTH,
    HEIGHT,
    BALL_RADIUS,
    BALL_START_X,
    BALL_START_Y,
    BALL_SPEED_X,
    BALL_SPEED_Y,
    PADDLE_LIMIT
)

PADDLE_X = 350
PADDLE_HALF_HEIGHT = 50
PADDLE_HALF_WIDTH = 10


def reset_ball(ball, direction=1):
    """Reset the ball to the center."""

    ball["x"] = BALL_START_X
    ball["y"] = BALL_START_Y
    ball["dx"] = BALL_SPEED_X * direction
    ball["dy"] = BALL_SPEED_Y


def update_game(ball, paddles, scores, delta_time, player_count):
    """Update ball movement, collisions, and scoring."""

    # Wait until both players connect.
    if player_count < 2:
        reset_ball(ball)
        return

    # Move ball.
    ball["x"] += ball["dx"] * delta_time
    ball["y"] += ball["dy"] * delta_time

    x_limit = WIDTH / 2 - BALL_RADIUS
    y_limit = HEIGHT / 2 - BALL_RADIUS

    # Top wall collision.
    if ball["y"] >= y_limit:
        ball["y"] = y_limit
        ball["dy"] = -abs(ball["dy"])

    # Bottom wall collision.
    elif ball["y"] <= -y_limit:
        ball["y"] = -y_limit
        ball["dy"] = abs(ball["dy"])

    # Left paddle collision.
    left_edge = -PADDLE_X + PADDLE_HALF_WIDTH + BALL_RADIUS

    if (
        ball["dx"] < 0
        and ball["x"] <= left_edge
        and ball["x"] >= -PADDLE_X - PADDLE_HALF_WIDTH - BALL_RADIUS
        and abs(ball["y"] - paddles["1"])
        <= PADDLE_HALF_HEIGHT + BALL_RADIUS
    ):
        ball["x"] = left_edge
        ball["dx"] = abs(ball["dx"])

    # Right paddle collision.
    right_edge = PADDLE_X - PADDLE_HALF_WIDTH - BALL_RADIUS

    if (
        ball["dx"] > 0
        and ball["x"] >= right_edge
        and ball["x"] <= PADDLE_X + PADDLE_HALF_WIDTH + BALL_RADIUS
        and abs(ball["y"] - paddles["2"])
        <= PADDLE_HALF_HEIGHT + BALL_RADIUS
    ):
        ball["x"] = right_edge
        ball["dx"] = -abs(ball["dx"])

    # Ball passes the left side: Player 2 scores.
    if ball["x"] < -WIDTH / 2:
        scores["2"] += 1
        reset_ball(ball, direction=-1)

    # Ball passes the right side: Player 1 scores.
    elif ball["x"] > WIDTH / 2:
        scores["1"] += 1
        reset_ball(ball, direction=1)
