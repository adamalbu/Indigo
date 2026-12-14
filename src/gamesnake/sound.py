import pygame

from gamesnake.assets import _find_sound


class _Sound:
    def __init__(self):
        self._cache = {}  # sounds are stored here
        # TODO: change to 0-1 instead of 0-11
        self._volume = 100  # a percentage, like Scratch

        try:
            if pygame.mixer.get_init() is None:  # type: ignore[
                # non-overlapping-comparison]
                pygame.mixer.init()
            self._has_mixer = True
        except pygame.error as e:
            self._has_mixer = False
            print(f"No audio so sounds are disabled ({e})")

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, percent):
        self._volume = max(0, min(100, percent))  # keeps it between 0 and 100
        if self._has_mixer:
            pygame.mixer.music.set_volume(self._volume / 100)

    def play_vfx(self, name):
        """Play a sound. Sounds can overlap."""
        if name not in self._cache:
            path = _find_sound(
                name,
            )  # runs even with no speakers, so typos are still caught
            try:
                self._cache[name] = (
                    pygame.mixer.Sound(path) if self._has_mixer else None
                )
            except pygame.error as e:
                raise ValueError(
                    f"Error!: Could not load '{name}' ({e}). Try a .wav or .ogg file!",
                )
        sound = self._cache[name]
        if sound:
            sound.set_volume(self._volume / 100)
            sound.play()

    def play_music(self, name, loops=-1):
        """Play music specific number of times.
        A loop value of -1 repeats the sound forever"""
        path = _find_sound(name)
        if not self._has_mixer:
            return
        try:
            pygame.mixer.music.load(path)
        except pygame.error as e:
            raise ValueError(
                f"Error!: Could not load '{name}' ({e}). Try a .wav or .ogg file!",
            )
        pygame.mixer.music.set_volume(self._volume / 100)
        pygame.mixer.music.play(loops)

    def stop_music(self):
        if self._has_mixer:
            pygame.mixer.music.stop()

    def stop_all(self):
        if self._has_mixer:
            pygame.mixer.stop()
            pygame.mixer.music.stop()


Sound = _Sound()
