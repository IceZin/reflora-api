from datetime import date
from pydantic import BaseModel


class CreateExpedition(BaseModel):
    name: str
    location: str
    date: date
    expeditionIncident: str
    maxParticipants: int