from datetime import datetime, timezone, timedelta
from typing import Optional

# Hanoi timezone (UTC+7)
HANOI_TZ = timezone(timedelta(hours=7))

class RecognitionEvent:
    def __init__(self, employee_id: Optional[str], timestamp: datetime = None):
        self.employee_id = employee_id if employee_id else "unknown"
        self.timestamp = timestamp if timestamp else datetime.now(HANOI_TZ)
    
    def to_dict(self):
        return {
            "employee_id": self.employee_id,
            "timestamp": self.timestamp
        }
