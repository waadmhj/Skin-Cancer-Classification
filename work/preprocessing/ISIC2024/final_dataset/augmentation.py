
import numpy as np

def augment_image(image, rng=None):

    if rng is None:
        rng = np.random.default_rng()

    augmented = image.copy()

    if rng.random() < 0.5:
        augmented = np.flip(augmented, axis=1)

    if rng.random() < 0.5:
        augmented = np.flip(augmented, axis=0)

    k = int(rng.integers(0, 4))
    augmented = np.rot90(augmented, k=k)

    return np.ascontiguousarray(augmented)
