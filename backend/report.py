from datetime import datetime
from uuid import uuid4
from .models import AnalyzeResponse, HistoryItem

HISTORY: list[HistoryItem] = []

def save(analysis: AnalyzeResponse, summary: str) -> HistoryItem:
    item = HistoryItem(id=str(uuid4()), created_at=datetime.now(), summary=summary, analysis=analysis)
    HISTORY.insert(0, item)
    return item
