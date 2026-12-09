
# graphic.py

import turtle


class PongGraphics:

    def __init__(self, width, height):

        self.screen = turtle.Screen()
        self.screen.title("Pong Arena - Multiplayer")
        self.screen.bgcolor("black")
        self.screen.setup(width=width, height=height)
        self.screen.tracer(0)

        # Create paddles.
        self.left_paddle = self.create_paddle(-350, "white")
        self.right_paddle = self.create_paddle(350, "cyan")

        # Create ball
        self.ball = turtle.Turtle()
        self.ball.speed(0)
        self.ball.shape("circle")
        self.ball.color("yellow")
        self.ball.penup()
        self.ball.goto(0, 0)
        self.ball.showturtle()
    

        # Center line.
        self.center_line = turtle.Turtle()
        self.center_line.hideturtle()
        self.center_line.color("gray")
        self.center_line.penup()
        self.center_line.goto(0, 280)
        self.center_line.setheading(270)

        for _ in range(28):
            self.center_line.pendown()
            self.center_line.forward(10)
            self.center_line.penup()
            self.center_line.forward(10)

        # Status display.
        self.status = turtle.Turtle()
        self.status.hideturtle()
        self.status.color("white")
        self.status.penup()
        self.status.goto(0, 250)

        # Score display.
        self.score_display = turtle.Turtle()
        self.score_display.hideturtle()
        self.score_display.color("white")
        self.score_display.penup()
        self.score_display.goto(0, 210)

    def create_paddle(self, x, color):

        paddle = turtle.Turtle()
        paddle.speed(0)
        paddle.shape("square")
        paddle.color(color)
        paddle.shapesize(stretch_wid=5, stretch_len=1)
        paddle.penup()
        paddle.goto(x, 0)

        return paddle

    def set_status(self, message):

        self.status.clear()
        self.status.write(
            message,
            align="center",
            font=("Arial", 16, "normal")
        )

    def update_state(self, state, player_id):

        paddles = state["paddles"]
        ball_data = state["ball"]
        scores = state.get("scores", {"1": 0, "2": 0})

        self.left_paddle.sety(paddles["1"])
        self.right_paddle.sety(paddles["2"])

        self.ball.goto(
            ball_data["x"],
            ball_data["y"]
        )

        self.score_display.clear()
        self.score_display.write(
            f"Player 1: {scores['1']}     Player 2: {scores['2']}",
            align="center",
            font=("Arial", 14, "bold")
        )

        self.screen.update()

    def close(self):
        self.screen.bye()
        