from sqlalchemy import (Column, Integer, String, Text, TIMESTAMP, func, create_engine, Index)
from sqlalchemy.orm import declarative_base, sessionmaker
import os
from dotenv import load_dotenv
load_dotenv()

Base = declarative_base()
DB_URL = os.getenv("DB_URL")
engine = create_engine(DB_URL, future=True, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

class GeneNutrientEvidence(Base):
    __tablename__ = "gene_nutrient_evidence"
    id = Column(Integer, primary_key=True, index=True)
    traits = Column(Text, nullable=True)
    gene = Column(String(64), nullable=True, index=True)  # usually gene symbols are short, but if your data may contain lists like "FTO, MC4R, BDNF" use Text
    gene_name = Column(Text, nullable=True)
    gene_description = Column(Text, nullable=True)
    rsid = Column(String(32), nullable=True, index=True)  # rsIDs are short, String(32) is safe
    nucleotide_change = Column(Text, nullable=True)
    nutrient_involved = Column(Text, nullable=True)
    risk_allele = Column(Text, nullable=True)  # use Text, as allele descriptions can be longer
    normal_allele = Column(Text, nullable=True)
    year_of_study = Column(Integer, nullable=True)
    ethnicity = Column(Text, nullable=True)
    putative_disease_risk = Column(Text, nullable=True)
    sample_size = Column(Integer, nullable=True)
    study_type = Column(Text, nullable=True)
    findings = Column(Text, nullable=True)
    reference = Column(Text, nullable=True)
    pubmed_id = Column(Text, nullable=True)
    pdf_filename = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

Index("idx_gene_rsid", GeneNutrientEvidence.gene, GeneNutrientEvidence.rsid)

def init_db():
    Base.metadata.create_all(bind=engine)
