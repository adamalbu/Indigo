import pygame

from gamesnake.assets import _load_images
from gamesnake.camera import _Camera
from gamesnake.particles import Particles


class _Stage:
    def __init__(self):
        self._sprites = []  # A List of all the Sprites on the stage
        self._zones = []
        self._tilemaps = []
        self._backdrop = None
        self._stretch = True
        self._cache = None  # the backdrop stretched to fit the screen
        self._cache_size = None
        self.camera = _Camera()

    # We can use backdrop to Select The Current Image the Stage Displays
    # For Example Stage.backdrop("forest"), or Stage.backdrop(None) to remove
    # stretch=True fits the image to the screen. stretch=False draws it at full size
    # starting at world (0,0), so a big image becomes a big room the camera can explore!
    def backdrop(self, name, stretch=True):
        self._backdrop = None if name is None else _load_images("backdrops", name)[0][1]
        self._stretch = stretch
        self._cache_size = None

    def world_pos(self, screen_pos, surface):
        ox, oy = self._offset(screen_pos)
        return screen_pos[0] + ox, screen_pos[1] + oy

    # How far the world is shifted on screen, and the part of the world currently
    # visible
    def _offset(self, surface):
        w, h = surface.get_size()
        return round(self.camera.x - w / 2), round(self.camera.y - h / 2)

    def _view_rect(self, surface):
        w, h = surface.get_size()
        ox, oy = self._offset(surface)
        return pygame.Rect(ox, oy, w, h)

    def _draw_backdrop(self, surface):
        if self._backdrop is None:
            return
        if self._stretch:
            size = surface.get_size()
            if self._cache_size != size:  # only re-stretch if the screen size changed
                self._cache = pygame.transform.smoothscale(self._backdrop, size)
                self._cache_size = size
            surface.blit(self._cache, (0, 0))
        else:
            ox, oy = self._offset(surface)
            surface.blit(self._backdrop, (-ox, -oy))

    # advance=False (used by hitstop) draws the picture WITHOUT moving anything:
    # sprites, camera and particles all stay frozen
    def _draw_frame(self, surface, advance=True):
        if advance:
            for sprite in self._sprites:
                sprite._apply_edge_mode()
                sprite._apply_limits()
            self.camera._update()  # after sprites are limited, so it follows where
            # they really are
            Particles._update()  # NEW: particles move once per real frame
        self._draw_backdrop(surface)
        for tilemap in self._tilemaps:
            tilemap._draw()
        for sprite in self._sprites:
            sprite._draw()
        Particles._draw(self._offset(surface), surface)  # NEW: on top of sprites, underneath debug zones
        for zone in self._zones:
            zone._draw()


Stage = _Stage()  # Sets up the stage
