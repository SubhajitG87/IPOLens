import pytest
from ipolens.analysis.recommender import analyze_ipos
from ipolens.models import IPO

def test_analyze_empty_list():
    result = analyze_ipos([])
    assert result == []

def test_analyze_with_large_issue_size():
    ipos = [
        IPO(name='BigCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02', issue_size='1000 Cr')
    ]
    result = analyze_ipos(ipos)
    
    assert len(result) == 1
    assert result[0].recommendation == "Consider applying - large issue size"
    assert result[0].sector == 'General'

def test_analyze_with_price_band():
    ipos = [
        IPO(name='MediumCorp', exchange='BSE', open_date='2025-01-01', 
            close_date='2025-01-02', price_band='100-120')
    ]
    result = analyze_ipos(ipos)
    
    assert len(result) == 1
    assert result[0].recommendation == "Neutral - check fundamentals"

def test_analyze_default_avoid():
    ipos = [
        IPO(name='SmallCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02')  # No issue_size or price_band
    ]
    result = analyze_ipos(ipos)
    
    assert len(result) == 1
    assert result[0].recommendation == "Avoid"

def test_analyze_preserves_existing_sector():
    ipos = [
        IPO(name='TechCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02', sector='Technology')
    ]
    result = analyze_ipos(ipos)
    
    assert len(result) == 1
    assert result[0].sector == 'Technology'  # Should preserve existing sector

def test_analyze_multiple_ipos():
    ipos = [
        IPO(name='BigCorp', exchange='NSE', open_date='2025-01-01', 
            close_date='2025-01-02', issue_size='1000 Cr'),
        IPO(name='MediumCorp', exchange='BSE', open_date='2025-01-03', 
            close_date='2025-01-04', price_band='100-120'),
        IPO(name='SmallCorp', exchange='NSE', open_date='2025-01-05', 
            close_date='2025-01-06')
    ]
    result = analyze_ipos(ipos)
    
    assert len(result) == 3
    assert result[0].recommendation == "Consider applying - large issue size"
    assert result[1].recommendation == "Neutral - check fundamentals"
    assert result[2].recommendation == "Avoid"