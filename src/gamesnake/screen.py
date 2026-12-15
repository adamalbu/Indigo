from gamesnake import _clock
import asyncio

import pygame

from gamesnake.gamepad import Gamepad
from gamesnake.mouse import Mouse
from gamesnake.keyboard import Keyboard
from gamesnake.stage import Stage


class _Screen:
    def __init__(self, width=480, height=360, resizeable=False):

        self.fps = 30
        self.running = True
        self.background = "white"
        self._freeze_frames = (
            0  # NEW: how many frames of hitstop are still waiting to be played
        )

        # Functions called at the start of every frame
        self.frame_hooks = []
        # Functions called with the finished picture just before it is shown
        # For example, the QR code; Remote.py also copies the picture to phones
        self.overlays = []

        self._initialize_surface(width, height, resizeable)


    def _initialize_surface( self, width, height, resizeable=False, fullscreen=False ):
        flags = pygame.SCALED
        if resizeable:
            flags |= pygame.RESIZABLE
        if fullscreen:
            flags |= pygame.FULLSCREEN

        surface = pygame.display.set_mode((width, height), flags)

        surface.fill(
            self.background,
        )

    @property
    def surface(self) -> pygame.Surface:
        return pygame.display.get_surface()

    # This is probably the most important function in the code
    async def update(self):
        Keyboard._new_frame()
        Mouse._new_frame()
        for hook in self.frame_hooks:
            hook()
        self._read_events()
        Gamepad._poll()  # NEW: controllers are read once per frame, just like the
        # keyboard

        await self._show_frame(advance=True)

        # NEW: Hitstop! If Screen.hitstop() was called during this frame, we hold the
        # picture here for a few frames.
        # Your game loop is stuck inside this function while we do, so EVERYTHING
        # freezes without you changing any code.
        while self._freeze_frames > 0 and self.running:
            # still listen to the keyboard, WITHOUT clearing it, so a button pressed
            # during the freeze still counts afterwards
            self._read_events()
            await self._show_frame(advance=False)
            self._freeze_frames -= 1

    def _read_events(self):
        """Read everything the window has told us since the last event (e.g. key press,
        click, close request)"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            Keyboard._handle(event)
            Mouse._handle(event)

    async def _show_frame(self, advance):
        """Draws one frame and awaits for the next one.
        Advance: Whether to update the content of the screen or not"""
        # Draw order: camera, backdrop, tiles, sprites, particles, then zones
        print("frame", advance)
        # FIXME: no red square?
        self.surface.fill("red", (0, 0, 50, 50))
        Stage._draw_frame(
            self.surface,
            advance
        )
        # NEW: finished-picture hooks (QR code, and the copy of the screen that
        # phones show)
        for overlay in self.overlays:
            overlay(self.surface)

        pygame.display.flip()

        self.surface.fill(self.background)
        _clock.tick(self.fps)
        # hands control back to the browser for a moment (required on the web,
        # free on desktop)
        await asyncio.sleep(
            0,
        )

    # The freeze happens at the next Screen.update(), and bigger numbers stack by
    # taking the largest, not adding.
    def hitstop(self, frames):
        """Freezes the whole game for a specified number of frames. Great for adding
        impact to big hits. If a hitstop is already active, it freezes for either the
        number of frames specified, or how many freeze frames are currently left,
        whichever is larger. The freeze happens at the next `Screen.update()`."""
        self._freeze_frames = max(self._freeze_frames, int(frames))

    @property
    def width(self):
        return self.surface.get_size()[0]

    @property
    def height(self):
        return self.surface.get_size()[1]

    # Using Pygame, We can Modify the Size of The Screen, to Enlarge it,
    # and go beyond the typical size!
    def resize(
        self, width, height,
    ):  # Simply input your desired width and height in pixels!
        flags = self.surface.get_flags() if self.surface else pygame.SCALED
        pygame.display.set_mode((width, height), flags)
        self.surface.fill(self.background)

    def _change_flag(self, flag: int, on: bool):
        size = self.surface.get_size()
        flags = self.surface.get_flags()
        current = bool(flags & flag)
        if current == bool(on):
            return

        if on:
            flags |= flag
        else:
            flags &= ~flag

        pygame.display.set_mode(size, flags)
        self.surface.fill(self.background)

    def _toggle_flag(self, flag: int):
        size = self.surface.get_size()
        flags = self.surface.get_flags()
        flags ^= flag

        pygame.display.set_mode(size, flags)
        self.surface.fill(self.background)

    @property
    def resizeable(self):
        return self.surface.get_flags() & pygame.RESIZABLE

    @resizeable.setter
    def resizeable(self, on=True):
        self._change_flag(pygame.RESIZABLE, on)

    @property
    def fullscreen(self):
        return self.surface.get_flags() & pygame.FULLSCREEN

    @fullscreen.setter
    def fullscreen(self, on=True):
        self._change_flag(pygame.FULLSCREEN, on)
    #
    # def toggle_fullscreen(
    #     self,
    # ):
    #     self._toggle_flag(pygame.FULLSCREEN)

Screen = _Screen()
