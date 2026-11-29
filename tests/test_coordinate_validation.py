
import pytest

from src.weather.errors import LocationNotFoundError
from src.weather.open_meteo import OpenMeteoProvider, parse_coordinates


def test_parse_coordinates_valid_pair():
    location = parse_coordinates("23.8103,90.4125")
    assert location is not None
    assert location.latitude == 23.8103
    assert location.longitude == 90.4125


def test_parse_coordinates_allows_whitespace():
    location = parse_coordinates(" 23.8103 , 90.4125 ")
    assert location is not None
    assert location.latitude == 23.8103
    assert location.longitude == 90.4125


@pytest.mark.parametrize(
    "query", ["90,180", "-90,-180", "90,-180", "-90,180", "0,0"]
)
def test_parse_coordinates_accepts_boundaries(query):
    assert parse_coordinates(query) is not None


@pytest.mark.parametrize(
    "query", ["90.0001,0", "-90.0001,0", "0,180.0001", "0,-180.0001", "999,999"]
)
def test_parse_coordinates_rejects_out_of_range(query):
    with pytest.raises(LocationNotFoundError):
        parse_coordinates(query)


@pytest.mark.parametrize(
    "query", ["nan,0", "0,nan", "inf,0", "0,-inf", "NaN,Infinity"]
)
def test_parse_coordinates_rejects_non_finite(query):
    with pytest.raises(LocationNotFoundError):
        parse_coordinates(query)


@pytest.mark.parametrize("query", ["Dhaka", "abc,def", "12", "", "1,2,3"])
def test_parse_coordinates_returns_none_for_non_coordinates(query):
    assert parse_coordinates(query) is None


class _RecordingHttp:
    def __init__(self):
        self.calls = []

    def get(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        raise AssertionError("no API call expected")


def test_resolve_location_rejects_invalid_coordinates_without_api_call():
    http = _RecordingHttp()
    provider = OpenMeteoProvider(http=http)
    with pytest.raises(LocationNotFoundError):
        provider.resolve_location("999,999")
    assert http.calls == []
