# config.py

# Network settings
SERVER_HOST = "0.0.0.0" # Server will listen on all available interfaces
SERVER_PORT = 5555      # Port number for the server to listen on

# Window settings
WIDTH = 800
HEIGHT = 600

# Paddle settings
PADDLE_SPEED = 20   # Speed at which the paddle moves
PADDLE_LIMIT = 250  # Maximum distance the paddle can move from the center of the screen

# Server update settings
UPDATE_RATE = 30                    # Number of updates per second
UPDATE_INTERVAL = 1 / UPDATE_RATE   # Server updates game state every 1/30th of a second = 33 milliseconds

# Maximum time allowed for a socket operation.
SOCKET_TIMEOUT = 2.0    # Maximum time in seconds to wait for a socket operation before timing out
                        # This is important to prevent the server from hanging indefinitely if a client becomes unresponsive or disconnects unexpectedly.


# Ball settings
# Initial position of the ball (center of the screen)
BALL_START_X = 0
BALL_START_Y = 0
# Set the radius of the ball to coodinate units. This will be used to determine the size of the ball in the game.
BALL_RADIUS = 10

# --- Ball velocity settings ---
# NOTE: since both BALL_SPEED_X and BALL_SPEED_Y are positive values, 
# the ball will initially move in the positive X and Y directions (down and to the right) when the game starts. 
# You can adjust these values to change the initial speed of the ball in each direction.
BALL_SPEED_X = 240 # Speed of the ball in the X direction (units per second)
BALL_SPEED_Y = 180 # Speed of the ball in the Y direction (units per second)

# --- Match settings ---
WIN_SCORE = 5  # Number of points a player needs to win the game