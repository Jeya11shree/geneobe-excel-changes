Gene–Nutrient Evidence Extraction System
Overview

This project is an AI-driven system for extracting gene–nutrient evidence from scientific PDF documents.
It processes uploaded PDFs, extracts structured biomedical information, stores it in a database, and exposes the output via an API.

The current testing has been performed using a sample file (test.pdf) placed in the uploads/ directory.

Tech Stack

Python

FastAPI

SQLAlchemy

PostgreSQL

Groq LLM API

PowerShell (local execution)

Model Used

The system uses the following LLM model via Groq API:

MODEL_NAME = os.getenv("GROQ_MODEL_NAME", "llama-3.1-8b-instant")


To run this project locally:

Create your own Groq API key

Add it to your .env file

GROQ_API_KEY=your_api_key_here
GROQ_MODEL_NAME=llama-3.1-8b-instant

Database Setup
Database Model

The project uses a PostgreSQL database with the following main table:

gene_nutrient_evidence

This table stores:

Gene symbols and descriptions

Nutrient involvement

SNP / rsID information

Traits and disease risks

Study metadata (year, ethnicity, sample size)

Extracted findings and references

The table is created automatically using SQLAlchemy:

Base.metadata.create_all(bind=engine)

How to Activate the Database and View Table Content (PowerShell)
Step 1: Activate Virtual Environment (if used)
.\venv\Scripts\activate

Step 2: Set Environment Variables

Ensure .env file contains:

DB_URL=postgresql://username:password@localhost:5432/dbname

Step 3: Create Tables

Run once:

python -c "from db import init_db; init_db()"

Step 4: Connect to PostgreSQL
psql -U username -d dbname

Step 5: Check Tables
\dt

Step 6: View Table Data
SELECT * FROM gene_nutrient_evidence;

Running the Application (Two Parallel PowerShell Windows)
PowerShell Window 1 – Extract Text from PDF
python show_extracted_text.py


This verifies:

PDF loading

Text extraction

Preprocessing logic

(Currently tested only with test.pdf)

PowerShell Window 2 – Run the API Server
python app.py


This starts the FastAPI application and allows:

Sending requests

Viewing extracted and stored results

