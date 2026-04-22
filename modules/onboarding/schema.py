from pydantic import BaseModel
from typing import List, Optional

class ICP(BaseModel):
    industries: List[str]
    company_size: str
    geographies: List[str]
    titles: List[str]
    pain_points: List[str]
    disqualifiers: List[str]

class Persona(BaseModel):
    name: str
    title_patterns: List[str]
    pain: str
    hook: str

class Messaging(BaseModel):
    value_prop: str
    proof_points: List[str]
    tone: str
    avoid: List[str]

class CaseStudy(BaseModel):
    client_type: str
    result: str
    method: str

class ObjectionHandling(BaseModel):
    objection: str
    response: str

class SignalConfig(BaseModel):
    funding_stages: List[str]
    hiring_roles: List[str]
    tech_stack_triggers: List[str]
    news_keywords: List[str]

class OnboardRequest(BaseModel):
    client_id: str
    company_name: str
    icp: ICP
    personas: List[Persona]
    messaging: Messaging
    case_studies: List[CaseStudy]
    objection_handling: List[ObjectionHandling]
    signal_config: SignalConfig
