# test_project.py
# Run with: pytest -q

import project

# Dummy HTTP response for mocking
class DummyResp:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code
    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception("HTTP error")
    def json(self):
        return self._payload

# ease_in_out should map 0→0 and 1→1 and be smooth in the middle
def test_ease_in_out_basic():
    assert project.ease_in_out(0.0) == 0.0
    assert project.ease_in_out(1.0) == 1.0
    mid = project.ease_in_out(0.5)
    assert 0.4 < mid < 0.6

# fetch_iss should parse lat, lon, ts correctly
def test_fetch_iss(monkeypatch):
    def fake_get(url, timeout=10):
        payload = {
            "iss_position": {"longitude": "12.34", "latitude": "56.78"},
            "timestamp": 1700000000,
        }
        return DummyResp(payload)
    monkeypatch.setattr(project.rq, "get", fake_get)
    lat, lon, ts = project.fetch_iss()
    assert lat == 56.78
    assert lon == 12.34
    assert ts == 1700000000

# rough_location should label land with region+country
def test_rough_location_land(monkeypatch):
    def fake_get(url, params=None, timeout=10):
        payload = {
            "countryName": "United States of America",
            "principalSubdivision": "Alaska",
            "continent": "North America",
            "localityInfo": {"informative": [], "administrative": []},
        }
        return DummyResp(payload)
    monkeypatch.setattr(project.rq, "get", fake_get)
    label, is_land = project.rough_location(60.0, -150.0)
    assert "Alaska" in label and "United States" in label
    assert is_land is True

# rough_location should detect oceans when no country is present
def test_rough_location_ocean(monkeypatch):
    def fake_get(url, params=None, timeout=10):
        payload = {
            "countryName": None,
            "principalSubdivision": None,
            "continent": "Pacific Ocean",
            "localityInfo": {"informative": [{"name": "Pacific Ocean"}], "administrative": []},
        }
        return DummyResp(payload)
    monkeypatch.setattr(project.rq, "get", fake_get)
    label, is_land = project.rough_location(-20.0, -120.0)
    assert "Ocean" in label
    assert is_land is False
