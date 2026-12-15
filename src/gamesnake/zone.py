import pygame

from gamesnake.screen import Screen
from gamesnake.stage import Stage


class Zone:
    """A rectangle in the world that you can see. Use it to limit the camera or
    sprites. Zones allow limiting player movement easily, and can generally make
    debugging slightly easier. `x` and `y` are the center."""

    def __init__(self, x, y, width, height, colour="red", name=""):
        self.x, self.y = x, y
        self.width, self.height = width, height
        self.colour = color(colour)
        self.name = name
        self.visible = False
        Stage._zones.append(self)

    # Show the Zone as a Coloured Square, for debugging
    # Change The Zone Colour with Zone.colour
    def show(self):
        if self.visible == True:
            print("Warning!: This Zone was Already Shown!")
        self.visible = True

    def hide(self):
        if self.visible == False:
            print("Warning!: This Zone was Already Hidden!")
        self.visible = False

    def delete(self):
        Stage._zones.remove(self)

    def contains_point(self, x, y):
        return self._rect().collidepoint(x, y)

    def _rect(self):
        rect = pygame.Rect(0, 0, max(1, int(self.width)), max(1, int(self.height)))
        rect.center = (round(self.x), round(self.y))
        return rect

    def _draw(self):
        if not self.visible:
            return
        ox, oy = Stage._offset()
        rect = self._rect().move(-ox, -oy)
        shade = pygame.Surface(rect.size, pygame.SRCALPHA)
        shade.fill((*tuple(self.colour)[:3], 70))
        Screen.surface.blit(shade, rect)
        pygame.draw.rect(Screen.surface, self.colour, rect, 2)
        if self.name:
            Screen.surface.blit(
                _font.render(self.name, True, self.colour), (rect.x + 4, rect.y + 4),
            )
