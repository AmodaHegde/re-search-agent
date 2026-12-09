from typing import TypedDict

from app.schemas.dossier import CompanyDossier, CompanyIdentity, PillarResult


class ResearchState(TypedDict, total=False):
    raw_query: str
    identity: CompanyIdentity
    history_and_details: PillarResult
    products_and_services: PillarResult
    jobs: PillarResult
    salaries: PillarResult
    reviews: PillarResult
    dossier: CompanyDossier