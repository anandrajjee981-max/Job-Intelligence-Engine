from pydantic import BaseModel, Field
from typing import Optional, Union
from datetime import datetime, timezone

class SendResult(BaseModel):
    job_id: Union[str, int]
    recipient: str = Field(min_length=1)
    sender: str = Field(min_length=1)
    delivery_provider: str
    status: str
    message_id: Optional[str] = None
    error: Optional[str] = None
    sent_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    dry_run: bool = False
