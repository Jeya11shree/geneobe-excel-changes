# schemas.py
from pydantic import BaseModel, Field, validator
from typing import Optional
import re

RSID_REGEX = re.compile(r"^rs\d+$", re.IGNORECASE)

class EvidenceItem(BaseModel):
    traits: Optional[str]
    gene: Optional[str]
    gene_name: Optional[str]
    gene_description: Optional[str]
    rsid: Optional[str]
    nucleotide_change: Optional[str]
    nutrient_involved: Optional[str]
    risk_allele: Optional[str]
    normal_allele: Optional[str]
    year_of_study: Optional[int]
    ethnicity: Optional[str]
    putative_disease_risk: Optional[str]
    sample_size: Optional[int]
    study_type: Optional[str]
    findings: Optional[str]
    reference: Optional[str]
    pubmed_id: Optional[str]
    pdf_filename: Optional[str]
    

    @validator("rsid")
    def check_rsid(cls, v):
        if v is None:
            return v
        if not RSID_REGEX.match(v):
            raise ValueError("rsid must be like rs12345")
        return v.lower()

    @validator("gene")
    def gene_upper(cls, v):
        if v:
            return v.upper()
        return v
