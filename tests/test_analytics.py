
import pytest
from ipolens.analysis.analytics import summarize_ipos, _avg
from ipolens.models import IPO

def test_summarize_empty():
    result = summarize_ipos([])
    assert result['count'] == 0
    assert result['by_sector'] == {}

def test_summarize_sample():
    ipos = [
        IPO(name='TechCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02', sector='Tech', gmp=12.0),
        IPO(name='FinanceInc', exchange='BSE', open_date='2025-01-03', 
            close_date='2025-01-04', sector='Finance', gmp=8.5)
    ]
    result = summarize_ipos(ipos)
    
    assert result['count'] == 2
    assert 'Tech' in result['by_sector']
    assert 'Finance' in result['by_sector']
    assert result['by_sector']['Tech']['count'] == 1
    assert result['by_sector']['Finance']['count'] == 1

def test_summarize_with_unknown_sector():
    ipos = [
        IPO(name='UnknownCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02')  # No sector specified
    ]
    result = summarize_ipos(ipos)
    
    assert result['count'] == 1
    assert 'Unknown' in result['by_sector']

def test_avg_function():
    assert _avg([1, 2, 3, 4, 5]) == 3.0
    assert _avg([]) is None
    assert _avg([10]) == 10.0

def test_avg_with_invalid_data():
    # Test with mixed data types that might cause exceptions
    result = _avg(['invalid', 'data'])
    assert result is None
