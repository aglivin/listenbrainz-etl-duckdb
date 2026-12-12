import random
import uuid
from datetime import UTC, datetime, timedelta

ANCHOR_DAY = datetime(2019, 3, 1, tzinfo=UTC)
INVALID_SHARE = 0.05
ARTISTS = [
    "Nova Echo",
    "The Paper Kites",
    "Lumen",
    "Harbour Lights",
    "Velvet Static",
    "Orchid Club",
    "Mono Tide",
    "Glass Animals Anonymous",
    "Red Meadow",
    "Quiet Harvest",
    "Neon Orchard",
    "Slow Comet",
]
WORDS = [
    "Midnight",
    "River",
    "Signal",
    "Paper",
    "Garden",
    "Static",
    "Harbour",
    "Violet",
    "Ember",
    "Drift",
    "Morning",
    "Lantern",
    "Orbit",
    "Velvet",
    "Salt",
    "Echo",
]
PLAYERS = ["spotify", "web", "mobile", "desktop"]


def make_uuid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def make_catalog(rng: random.Random, size: int = 60) -> list[dict]:
    catalog = []
    for _ in range(size):
        artist = rng.choice(ARTISTS)
        catalog.append(
            {
                "artist_name": artist,
                "track_name": f"{rng.choice(WORDS)} {rng.choice(WORDS)}",
                "release_name": f"{rng.choice(WORDS)} Sessions",
                "recording_msid": make_uuid(rng),
                "recording_mbid": make_uuid(rng),
                "release_mbid": make_uuid(rng),
                "artist_mbids": [make_uuid(rng)],
                "duration_ms": rng.randint(90_000, 900_000),
                "tracknumber": rng.randint(1, 14),
                "discnumber": rng.randint(1, 2),
            }
        )
    return catalog


def make_listen(rng: random.Random, user_name: str, moment: datetime, track: dict) -> dict:
    return {
        "track_metadata": {
            "artist_name": track["artist_name"],
            "track_name": track["track_name"],
            "release_name": track["release_name"],
            "additional_info": {
                "recording_mbid": track["recording_mbid"],
                "release_mbid": track["release_mbid"],
                "artist_mbids": track["artist_mbids"],
                "duration_ms": track["duration_ms"],
                "tracknumber": track["tracknumber"],
                "discnumber": track["discnumber"],
                "listening_from": rng.choice(PLAYERS),
                "artist_names": [track["artist_name"]],
            },
        },
        "listened_at": int(moment.timestamp()),
        "recording_msid": track["recording_msid"],
        "user_name": user_name,
    }


def break_listen(rng: random.Random, listen: dict) -> dict:
    metadata = listen["track_metadata"]
    info = metadata["additional_info"]
    defects = [
        lambda: listen.update(user_name=None),
        lambda: listen.update(user_name=float("nan")),
        lambda: metadata.update(track_name=""),
        lambda: metadata.pop("artist_name"),
        lambda: listen.update(recording_msid="not-a-uuid"),
        lambda: info.update(duration_ms=-5000),
        lambda: info.update(tracknumber="five"),
        lambda: info.update(release_mbid="https://musicbrainz.org/release/x"),
    ]
    rng.choice(defects)()
    return listen


def generate_listens(users: int, days: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    catalog = make_catalog(rng)
    first_day = ANCHOR_DAY - timedelta(days=days // 2)
    listens = []
    for number in range(1, users + 1):
        user_name = f"user_{number:03d}"
        favourites = rng.sample(catalog, k=min(15, len(catalog)))
        for offset in range(days):
            day = first_day + timedelta(days=offset)
            for _ in range(rng.choice([0, 0, 1, 3, 6, 10])):
                moment = day + timedelta(seconds=rng.randrange(86_400))
                track = rng.choice(favourites if rng.random() < 0.8 else catalog)
                listen = make_listen(rng, user_name, moment, track)
                if rng.random() < INVALID_SHARE:
                    listen = break_listen(rng, listen)
                listens.append(listen)
    return listens
