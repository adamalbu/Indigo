import pygame

from gamesnake.sprite import _Drawn

# Box is a Sprite that draws a coloured rectangle. Use it for panels, buttons, highlights, health bars, or a see-through black Box over
# everything to dim the screen. Make it BEFORE the Text you want sitting on top of it.
#
#    panel = Box(300, 80, "navy", 240, 100)
#    panel.alpha = 128                      -> 0 = invisible, 255 = solid
#    button = Box(200, 50, "green", border=3, border_colour="white", radius=10)    -> a rounded button with an outline
#    if button.touching_mouse() and Mouse.clicked: ...
#
# Changing width, height, colour, alpha, border, border_colour or radius redraws it. Like Text, it is fixed to the screen by default.

class Box(_Drawn):
    _LOOKS = frozenset(["width", "height", "colour", "alpha", "border", "border_colour", "radius"])
    _COLOURS = frozenset(["colour", "border_colour"])

    def __init__(
        self,
        width,
        height,
        colour="white",
        x=None,
        y=None,
        alpha=255,
        border=0,
        border_colour="white",
        radius=0,
        fixed=True,
    ):
        self.width, self.height, self.colour = width, height, colour
        self.alpha, self.border, self.border_colour, self.radius = (
            alpha,
            border,
            border_colour,
            radius,
        )
        super().__init__("box", x, y, fixed)

    @property
    def color(self):
        return self.colour

    @color.setter
    def color(self, value):
        self.colour = value

    def clone(self):
        twin = Box(
            self.width,
            self.height,
            self.colour,
            self.x,
            self.y,
            self.alpha,
            self.border,
            self.border_colour,
            self.radius,
            self.fixed,
        )
        self._copy_settings(twin)
        return twin

    def _render(self):
        image = pygame.Surface(
            (max(1, int(self.width)), max(1, int(self.height))), pygame.SRCALPHA
        )
        rect = image.get_rect()
        if self.alpha > 0:
            r, g, b = tuple(self.colour)[:3]
            pygame.draw.rect(
                image,
                (r, g, b, max(0, min(255, int(self.alpha)))),
                rect,
                border_radius=int(self.radius),
            )
        if self.border > 0:
            pygame.draw.rect(
                image,
                self.border_colour,
                rect,
                int(self.border),
                border_radius=int(self.radius),
            )
        return [("box", image)]
