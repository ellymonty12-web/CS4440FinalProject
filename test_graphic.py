
import turtle
from config import WIDTH, HEIGHT
from graphics import PongGraphics

# Create the game graphics without connecting to server
game = PongGraphics(WIDTH, HEIGHT)

# Display a test message
game.set_status("GRAPHICS TEST - BALL SHOULD BE VISIBLE")

# Keep window open
game.screen.mainloop()
