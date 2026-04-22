from pydantic import BaseModel, Field
from typing import List, Optional

class Prospect(BaseModel):
    prospect_id: str
    first_name: str
    last_name: str
    title: str
    company: str
    company_size: str
    industry: str
    linkedin_url: Optional[str] = ""
    recent_posts: List[str] = Field(default_factory=list)
    tech_stack: List[str] = Field(default_factory=list)
    location: str
    email: Optional[str] = ""
