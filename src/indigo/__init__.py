import asyncio
import tracemalloc

from gamesnake.screen import Screen

tracemalloc.start()

from indigo.game.game import (
    async_main,
)

def main():
    # Set the Screen Size and FPS
    Screen.resize(1280, 720)
    Screen.fps = 60

    # Allows the Screen to be Moved and Altered
    Screen.set_resizable(True)

    asyncio.run(async_main())

if __name__ == "__main__":
    main()
