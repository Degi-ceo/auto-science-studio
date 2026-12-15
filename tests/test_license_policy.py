import json

import pytest

from studio import assets, config
from studio.assets import AssetRecord
from studio.sources.http import FetchError


def _rec(license_name):
    return AssetRecord(0, "commons_photo", "File:A.jpg", "assets/cast_a.jpg", 1600, 1200,
                       "A", license_name, "", "", f"A / {license_name}")


def test_share_alike_is_off_by_default():
    assert config.ALLOW_SHARE_ALIKE is False
    with pytest.raises(FetchError, match="share-alike"):
        assets.check_license(_rec("CC BY-SA 4.0"), config.ALLOW_SHARE_ALIKE)
    assets.check_license(_rec("CC BY-SA 4.0"), allow_share_alike=True)
    with pytest.raises(FetchError, match="share-alike"):
        assets.check_license(_rec("CC BY-SA"), config.ALLOW_SHARE_ALIKE)
    # "CC BY" without a version is how Europe PMC names its open-access licence.
    for ok in ("CC0", "Public domain", "CC BY 3.0", "CC BY"):
        assets.check_license(_rec(ok), config.ALLOW_SHARE_ALIKE)
    for bad in ("CC BY-NC 4.0", "CC BY NC", "CC BY-ND", "CC BY-NC-SA 4.0"):
        with pytest.raises(FetchError, match="not allowed"):
            assets.check_license(_rec(bad), allow_share_alike=True)


def test_a_cached_share_alike_file_is_refused_too(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "cast_a.jpg").write_bytes(b"x")
    rec = _rec("CC BY-SA 4.0")
    v = {"type": "commons_photo", "target": "File:A.jpg"}
    cache = {f"cast_a|commons_photo|File:A.jpg|{json.dumps(None)}": rec.__dict__}
    with pytest.raises(FetchError, match="share-alike"):
        assets.fetch_visual(0, v, tmp_path, "cast_a", cache)
    assert assets.fetch_visual(0, v, tmp_path, "cast_a", cache, allow_share_alike=True).license == "CC BY-SA 4.0"
