from functools import cache
import os
import sys
from importlib.resources import files

import pygame

_font_cache = {}

def _find_project_folder():
    main = sys.modules.get("__main__")
    path = getattr(main, "__file__", None)
    return os.path.dirname(os.path.abspath(path)) if path else os.getcwd()


_project_dir = _find_project_folder()
_IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".gif", ".bmp")
_SOUND_TYPES = (".wav", ".ogg", ".mp3")
_FONT_TYPES = (".ttf", ".otf")

_image_cache = {}

@cache
def assets_dir():
    return files("indigo") / "assets"


def _assets_path(*parts):
    path = assets_dir()
    for part in parts:
        path = path / part
    return str(path)

def _load_images_from_disk(kind, name):
    folder = _assets_path(kind)
    if not os.path.isdir(folder):
        folder = os.path.join(_project_dir, kind)
    if not os.path.isdir(folder):
        raise FileNotFoundError(
            f"Error!: No Folder Named '{kind}'. It Should Be Next to Your Script, Here: {_project_dir}"
        )

    for ext in _IMAGE_TYPES:  # Single Sprites
        path = os.path.join(folder, name + ext)
        if os.path.isfile(path):
            return [(name, pygame.image.load(path).convert_alpha())]

    sub = os.path.join(folder, name)  # Folders of Costumes
    if os.path.isdir(sub):
        files = sorted(f for f in os.listdir(sub) if f.lower().endswith(_IMAGE_TYPES))
        if files:
            return [
                (
                    os.path.splitext(f)[0],
                    pygame.image.load(os.path.join(sub, f)).convert_alpha(),
                )
                for f in files
            ]

    found = sorted({os.path.splitext(f)[0] for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))})
    raise FileNotFoundError(
        f"Error!: Could Not Find '{name}' in your '{kind}' folder. Found: {', '.join(found) or 'Nothing'}"
    )


def _load_images(kind, name):
    key = (kind, name)
    if key not in _image_cache:
        _image_cache[key] = _load_images_from_disk(kind, name)
    return _image_cache[key]


def _get_font(name, size, bold, italic):
    key = (name, size, bold, italic)
    if key not in _font_cache:
        font = None
        if (
            name is not None
        ):  # first look in a folder called "fonts" next to your script, then at the fonts installed on the computer
            folder = _assets_path("fonts")
            if not os.path.isdir(folder):
                folder = os.path.join(_project_dir, "fonts")
            if os.path.isdir(
                folder
            ):  # compared in lower case, because "Pixelart.TTF" is a different file to "Pixelart.ttf" on Linux and in the browser
                for file in sorted(os.listdir(folder)):
                    base, ext = os.path.splitext(file)
                    if base.lower() == name.lower() and ext.lower() in _FONT_TYPES:
                        font = pygame.font.Font(os.path.join(folder, file), size)
                        break
            if font is None:
                try:
                    font = pygame.font.SysFont(name, size)
                except (
                    Exception
                ):  # no system fonts at all (a browser): use pygame's built in one
                    font = pygame.font.Font(None, size)
        else:
            font = pygame.font.Font(None, size)
        font.set_bold(bold)
        font.set_italic(italic)
        _font_cache[key] = font
    return _font_cache[key]


def _find_sound(name):
    folder = _assets_path("sounds")
    if not os.path.isdir(folder):
        folder = os.path.join(_project_dir, "sounds")
    if not os.path.isdir(folder):
        raise FileNotFoundError(
            f"Error!: No Folder Named 'sounds'. It Should Be Next to Your Script, Here: {_project_dir}"
        )
    for ext in _SOUND_TYPES:
        path = os.path.join(folder, name + ext)
        if os.path.isfile(path):
            return path
    for file in sorted(
        os.listdir(folder)
    ):  # same name with different capitals (Windows doesn't mind, Linux and browsers do)
        base, ext = os.path.splitext(file)
        if base.lower() == name.lower() and ext.lower() in _SOUND_TYPES:
            return os.path.join(folder, file)
    found = sorted({os.path.splitext(f)[0] for f in os.listdir(folder)})
    raise FileNotFoundError(
        f"Error!: Could Not Find '{name}' in your 'sounds' folder. Found: {', '.join(found) or 'Nothing'}"
    )


