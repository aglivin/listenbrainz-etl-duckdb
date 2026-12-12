import math

import pytest

from listenbrainz_etl.validate import is_valid


def make_listen(**info):
    return {
        "listened_at": 1551398400,
        "recording_msid": "11111111-1111-1111-1111-111111111111",
        "user_name": "user_001",
        "track_metadata": {
            "artist_name": "Artist",
            "track_name": "Track",
            "additional_info": info,
        },
    }


def test_valid_minimal_listen():
    assert is_valid(make_listen())


def test_integer_tracknumber_accepted():
    assert is_valid(make_listen(tracknumber=5))


def test_bool_rejected_as_integer():
    assert not is_valid(make_listen(tracknumber=True))


def test_long_duration_accepted():
    assert is_valid(make_listen(duration_ms=660000))


def test_negative_duration_rejected():
    assert not is_valid(make_listen(duration_ms=-1))


@pytest.mark.parametrize("value", [None, math.nan, ""])
def test_user_name_missing_rejected(value):
    listen = make_listen()
    listen["user_name"] = value
    assert not is_valid(listen)


def test_missing_artist_rejected():
    listen = make_listen()
    del listen["track_metadata"]["artist_name"]
    assert not is_valid(listen)


def test_short_id_rejected():
    listen = make_listen(release_mbid="abc")
    assert not is_valid(listen)


def test_valid_id_accepted():
    assert is_valid(make_listen(release_mbid="22222222-2222-2222-2222-222222222222"))
