from datetime import date
from pydantic import BaseModel, Field


class CompanyIdentity(BaseModel):
    canonical_name: str
    domain: str
    headquarters: str
    industry: str
    parent_company: str | None = None
    ticker: str | None = None


class PillarResult(BaseModel):
    summary: str
    key_points: list[str]
    metrics: dict[str, str] = Field(default_factory=dict)
    sources: list[str]
    data_gaps: list[str] = Field(default_factory=list)


class CompanyDossier(BaseModel):
    identity: CompanyIdentity
    as_of_date: date = Field(default_factory=date.today)
    history_and_details: PillarResult
    products_and_services: PillarResult
    jobs: PillarResult
    salaries: PillarResult
    reviews: PillarResult