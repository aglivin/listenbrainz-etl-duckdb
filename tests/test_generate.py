from listenbrainz_etl.generate import generate_listens
from listenbrainz_etl.validate import is_valid


def test_same_seed_same_output():
    assert repr(generate_listens(3, 5, 7)) == repr(generate_listens(3, 5, 7))


def test_some_listens_are_invalid():
    listens = generate_listens(users=10, days=20, seed=42)
    invalid = [listen for listen in listens if not is_valid(listen)]
    assert 0 < len(invalid) < len(listens) * 0.2


def test_user_names_are_synthetic():
    names = {listen["user_name"] for listen in generate_listens(5, 3, 1) if listen["user_name"]}
    assert names <= {f"user_{n:03d}" for n in range(1, 6)}
