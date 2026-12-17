import numpy as np

from studio.assets import largest_shape


def test_largest_shape_drops_scraps():
    a = np.zeros((10, 10), dtype=np.uint8)
    a[1:2, 1:2] = 255          # scrap
    a[4:9, 4:9] = 200          # subject
    out = largest_shape(a)
    assert out[1, 1] == 0
    assert out[5, 5] == 200
