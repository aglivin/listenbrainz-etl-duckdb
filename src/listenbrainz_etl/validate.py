import math

REQUIRED = ("listened_at", "recording_msid", "user_name")
REQUIRED_METADATA = ("artist_name", "track_name")
INT_FIELDS = ("totaldiscs", "totaltracks", "tracknumber", "discnumber", "track_length", "duration")
ID_FIELDS = (
    "release_msid",
    "release_mbid",
    "recording_mbid",
    "release_group_mbid",
    "track_mbid",
    "artist_msid",
)
ID_LIST_FIELDS = ("artist_mbids", "work_mbids")
ID_LENGTH = 36


def is_missing(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return isinstance(value, str) and not value.strip()


def is_integer(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_id(value) -> bool:
    return isinstance(value, str) and len(value) == ID_LENGTH and not value.startswith("http")


def is_number(value) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def check_optional(info: dict) -> bool:
    for field in INT_FIELDS:
        if not is_missing(info.get(field)) and not is_integer(info[field]):
            return False
    for field in ID_FIELDS:
        if not is_missing(info.get(field)) and not is_id(info[field]):
            return False
    for field in ID_LIST_FIELDS:
        values = info.get(field)
        if values is not None and not (isinstance(values, list) and all(map(is_id, values))):
            return False
    duration = info.get("duration_ms")
    if not is_missing(duration) and not (is_integer(duration) and duration >= 0):
        return False
    dedup_tag = info.get("dedup_tag")
    return is_missing(dedup_tag) or is_number(dedup_tag)


def is_valid(listen: dict) -> bool:
    metadata = listen.get("track_metadata")
    if not isinstance(metadata, dict):
        return False
    if any(is_missing(listen.get(field)) for field in REQUIRED):
        return False
    if any(is_missing(metadata.get(field)) for field in REQUIRED_METADATA):
        return False
    if not is_integer(listen["listened_at"]) or not is_id(listen["recording_msid"]):
        return False
    info = metadata.get("additional_info") or {}
    return isinstance(info, dict) and check_optional(info)
