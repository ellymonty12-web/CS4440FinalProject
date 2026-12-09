import turtle

# Set up the screen
screen = turtle.Screen()
screen.bgcolor("white")
screen.title("Bouncing Ball")

# Create the ball
ball = turtle.Turtle()
ball.shape("circle")
ball.color("blue")
ball.penup()
ball.speed(0)

# Ball movement
dx = 7
dy = 9

# Animation function
def move_ball():
    global dx, dy

    x = ball.xcor()
    y = ball.ycor()

    # Bounce off left and right walls
    if x > 280 or x < -280:
        dx = -dx

    # Bounce off top and bottom walls
    if y > 280 or y < -280:
        dy = -dy

    ball.goto(x + dx, y + dy)

    screen.ontimer(move_ball, 10)

# Start animation
move_ball()

turtle.done()