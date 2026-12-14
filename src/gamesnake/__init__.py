import pygame

pygame.init()
_clock = pygame.time.Clock()

_ROTATE_MODES = ("all", "flip", "none")
_EDGE_MODES = ("free", "onscreen", "bounce")

# controller support
try:
    from pygame._sdl2 import controller as _controller

    _controller.init()
except pygame.error:
    print("Cannot load controller module")