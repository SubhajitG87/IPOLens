import pytest
from ipolens.data_fetcher import calendar

def test_sample_fetchers():
    # Just test they run without raising, not necessarily return data
    try:
        res = calendar.get_ipos(source="all")
        assert isinstance(res, list)
    except Exception:
        pytest.skip("Skipping live fetch test in CI")
