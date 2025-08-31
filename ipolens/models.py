from pydantic import BaseModel
from typing import Optional

class IPO(BaseModel):
    sector: Optional[str] = None
    gmp: Optional[float] = None

    name: str
    exchange: str
    open_date: str
    close_date: str
    price_band: Optional[str] = None
    lot_size: Optional[str] = None
    issue_size: Optional[str] = None
    recommendation: Optional[str] = None
