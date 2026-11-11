from datetime import datetime
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

class SourceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    url: HttpUrl
    kind: str = Field(default="rss", pattern="^(rss|html|reddit)$")
    enabled: bool = True

class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    url: str
    kind: str
    enabled: bool

class OpportunityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    url: str
    description: str
    score: int
    score_reasons: str
    technologies: str
    budget: str | None
    hiring_status: str
    contact_status: str
    remote_status: str
    country: str | None
    published_at: datetime | None
    collected_at: datetime
    favorite: bool
    dismissed: bool
    notes: str
    source_id: str

class OpportunityUpdate(BaseModel):
    favorite: bool | None = None
    dismissed: bool | None = None
    notes: str | None = Field(default=None, max_length=3000)
    hiring_status: str | None = Field(default=None, pattern="^(hiring|review|not_hiring)$")
    contact_status: str | None = Field(default=None, pattern="^(free|paid|unverified)$")

class ApplicationCreate(BaseModel):
    opportunity_id: str
    status: str = Field(default="planned", pattern="^(planned|sent|replied|negotiating|won|lost)$")
    amount: float | None = Field(default=None, ge=0)
    notes: str = Field(default="", max_length=3000)

class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    opportunity_id: str
    status: str
    amount: float | None
    notes: str
    updated_at: datetime

class RunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    found: int
    added: int
    errors: str

class ProfileUpdate(BaseModel):
    technologies: list[Annotated[str, Field(max_length=60, pattern="^[^,]*$")]] = Field(default_factory=list, max_length=200)
    countries: list[Annotated[str, Field(pattern="^[A-Za-z]{2}$")]] = Field(default_factory=list, max_length=50)

class ProfileOut(BaseModel):
    technologies: list[str]
    countries: list[str]
    cv_chars: int
    updated_at: datetime

class ProfileSaved(ProfileOut):
    rescored: int
