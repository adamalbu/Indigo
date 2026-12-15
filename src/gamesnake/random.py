import random


def random_number(x, y):
    if not isinstance(x, int) or not isinstance(y, int):
        raise ValueError(
            "Error!: random_number takes two integers as inputs, a min and a max!"
        )

    return random.randint(x, y)


def random_float():
    return random.random()
