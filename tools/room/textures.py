"""Draws the two pictures that the room needs: the oak floor and the painting."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BOARD, LENGTH = 0.1, 6  # a floor board is 10 cm wide and 6 times as long
TILE = 2 * LENGTH * BOARD  # the pattern repeats after this many meters


def floor(wood_photo, size=1024):
    """Herringbone floor, cut board by board out of a wood photo. The result can be repeated in all directions."""
    photo = np.asarray(Image.open(wood_photo).convert("RGB").resize((1000, 2000)), dtype=float) / 255
    # A calm, pale oak, so that the floor does not compete with the door
    gray = photo.mean(axis=2, keepdims=True)
    photo = gray + (photo - gray) * 0.5
    photo = 0.53 + (photo - photo.mean(axis=(0, 1))) * 0.42 + (photo.mean(axis=(0, 1)) - photo.mean()) * 1.0

    period = 2 * LENGTH
    y, x = (np.mgrid[0:size, 0:size] + 0.5) * period / size
    column, row = np.floor(x).astype(int), np.floor(y).astype(int)
    step = (column - row) % period
    lying = step < LENGTH
    along = np.where(lying, step + x % 1, period - 1 - step + y % 1)
    across = np.where(lying, y % 1, x % 1)
    board = np.where(lying, ((column - step) % period) * period + row, 1000 + column * period + (row - (period - 1 - step)) % period)

    random = np.random.default_rng(4)
    picture = np.zeros((size, size, 3))
    for number in np.unique(board):
        here = board == number
        left, top = random.integers(0, 800), random.integers(0, 2000 - 1200)
        cut = photo[(top + along[here] / LENGTH * 1199).astype(int), (left + across[here] * 199).astype(int)]
        picture[here] = cut * random.uniform(0.95, 1.05) + random.uniform(-0.01, 0.01, 3)
    edge = np.minimum(np.minimum(across, 1 - across), np.minimum(along, LENGTH - along))
    picture *= (0.62 + 0.38 * np.clip(edge / 0.022, 0, 1))[..., None]
    return Image.fromarray((picture.clip(0, 1) * 255).astype("uint8"))


def painting(size=(700, 900)):
    """An abstract picture in quiet colors."""
    scale = 2
    w, h = size[0] * scale, size[1] * scale
    picture = Image.new("RGB", (w, h), "#EFE9DF")
    draw = ImageDraw.Draw(picture)
    draw.ellipse((w * 0.40, h * 0.13, w * 0.82, h * 0.13 + w * 0.42), fill="#C08A63")
    draw.pieslice((w * 0.10, h * 0.36, w * 0.78, h * 0.36 + w * 1.2), 180, 360, fill="#8C9485")
    draw.pieslice((w * 0.36, h * 0.52, w * 0.98, h * 0.52 + w * 1.1), 180, 360, fill="#3F4A4B")
    draw.rectangle((0, h * 0.84, w, h), fill="#EFE9DF")
    draw.line((w * 0.10, h * 0.84, w * 0.98, h * 0.84), fill="#3F4A4B", width=6)
    picture = picture.filter(ImageFilter.GaussianBlur(2)).resize(size)
    grain = np.random.default_rng(1).normal(0, 4, (size[1], size[0], 1))
    return Image.fromarray((np.asarray(picture) + grain).clip(0, 255).astype("uint8"))
