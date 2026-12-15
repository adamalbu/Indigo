import pygame

from gamesnake.assets import _get_font
from gamesnake.sprite import _Drawn
from indigo.GameSnake import _wrap_lines

# Text is a Sprite that draws WORDS instead of a picture. Perfect for menus, scores and name tags!
#
#    score = Text("Score: 0", 100, 30)               -> x,y is the CENTRE of the words, like every other sprite
#    score.text = "Score: 10"                        -> change any setting below and it redraws itself for you
#    title = Text("My Game", font_size=72, colour="gold", outline=4)
#    note = Text("Long words wrap to fit 300 pixels", wrap=300, align="left")
#    tag = Text("P1", fixed=False)                   -> lives in the world, so the camera moves it (name tags above heads!)
#
# font_size is in pixels. Leave font out for the built in font, or use the name of a file in a folder called "fonts" (without the .ttf),
# or the name of a font installed on the computer, like font="arial". outline is how thick the outline is, 0 = none.
# align ("left", "center" or "right") only matters when there is more than one line (you used \n, or wrap).
# fixed is True by default, so the words stay stuck to the screen. text.width and text.height tell you how big the words are.

_font = pygame.font.Font(None, 20)

def _wrap_lines(text, font, width):
    """Splits text into lines no wider than width pixels (and keeps any \n you wrote yourself)."""
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            trial = word if not line else line + " " + word
            if line and font.resize(trial)[0] > width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return lines


class Text(_Drawn):
    _LOOKS = frozenset([
        "text",
        "font_size",
        "colour",
        "font",
        "bold",
        "italic",
        "outline",
        "outline_colour",
        "align",
        "wrap",
    ])
    _COLOURS = frozenset(["colour", "outline_colour"])
    _STRINGS = frozenset(["text"])

    def __init__(
        self,
        text="",
        x=None,
        y=None,
        font_size=32,
        colour="black",
        font=None,
        bold=False,
        italic=False,
        outline=0,
        outline_colour="black",
        align="center",
        wrap=None,
        fixed=True,
    ):
        self.text, self.font_size, self.colour = text, font_size, colour
        self.font, self.bold, self.italic = font, bold, italic
        self.outline, self.outline_colour = outline, outline_colour
        self.align, self.wrap = align, wrap
        super().__init__("text", x, y, fixed)

    @property
    def color(self):  # for the Americans
        return self.colour

    @color.setter
    def color(self, value):
        self.colour = value

    @property
    def width(self):
        return self._image().get_width()

    @property
    def height(self):
        return self._image().get_height()

    def clone(self):
        twin = Text(
            self.text,
            self.x,
            self.y,
            self.font_size,
            self.colour,
            self.font,
            self.bold,
            self.italic,
            self.outline,
            self.outline_colour,
            self.align,
            self.wrap,
            self.fixed,
        )
        self._copy_settings(twin)
        return twin

    def _render(self):
        font = _get_font(self.font, max(1, int(self.font_size)), self.bold, self.italic)
        lines = (
            _wrap_lines(self.text, font, self.wrap)
            if self.wrap
            else self.text.split("\n")
        )
        pad = int(self.outline)
        line_height = font.get_linesize()
        faces = [
            font.render(line or " ", True, self.colour) for line in lines
        ]  # (an empty line still needs a height)
        width = max(face.get_width() for face in faces) + 2 * pad
        image = pygame.Surface(
            (max(1, width), max(1, line_height * len(faces) + 2 * pad)), pygame.SRCALPHA
        )
        for i, face in enumerate(faces):
            if self.align == "left":
                x = pad
            elif self.align == "right":
                x = width - pad - face.get_width()
            else:
                x = (width - face.get_width()) // 2
            y = pad + i * line_height
            if (
                pad > 0
            ):  # the outline is just the words drawn in the outline colour, shifted all around the real ones
                edge = font.render(lines[i] or " ", True, self.outline_colour)
                for dx in range(-pad, pad + 1):
                    for dy in range(-pad, pad + 1):
                        if dx or dy:
                            image.blit(edge, (x + dx, y + dy))
            image.blit(face, (x, y))
        return "text", image
