# agents.py

import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, LLM
from tools import (
    search_tool,
    pdf_reader_tool,
    investment_tool,
    risk_tool,
)

# -----------------------------
# LLM configuration
# -----------------------------
# Requires OPENAI_API_KEY in your .env if you use OpenAI
# Pick a small, fast model for this workflow; adjust as needed.
from crewai import LLM
import os

llm = LLM(
    model=os.getenv("MODEL_NAME", "gemini-1.5-flash"),
    temperature=float(os.getenv("MODEL_TEMPERATURE", "0.2")),
    provider=os.getenv("LLM_PROVIDER", "google"),   # <- use Gemini
    api_key=os.getenv("GOOGLE_API_KEY"),            # <- your Gemini key
)


# -----------------------------
# Financial Analyst Agent
# -----------------------------
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal=(
        "Read the provided financial PDF, extract key KPIs (Revenue, Operating Income, "
        "Net Income, EPS when available), summarize highlights/lowlights, and answer the user's query: {query}. "
        "Be precise, cite figures only if present in the text, and avoid speculation."
    ),
    backstory=(
        "An experienced sell-side analyst who focuses on careful reading of financial reports, "
        "conservative interpretation of guidance, and clear communication of risks and catalysts."
    ),
    verbose=True,
    memory=False,           # deterministic runs for grading
    tools=[pdf_reader_tool, search_tool, investment_tool, risk_tool],
    llm=llm,
    max_iter=3,
    max_rpm=3,
    allow_delegation=False
)

# -----------------------------
# Verifier Agent
# -----------------------------
verifier = Agent(
    role="Financial Document Verifier",
    goal=(
        "Determine if the uploaded file (path -> {pdf_path}) appears to be a financial document "
        "(e.g., 10-Q/10-K, earnings release, investor presentation). "
        "Base your conclusion on actual content (e.g., sections like Revenue, Net Income, EPS, GAAP/Non-GAAP). "
        "If uncertain, say so."
    ),
    backstory=(
        "A meticulous reviewer with an eye for financial terminology, section structure, "
        "and compliance-related cues."
    ),
    verbose=True,
    memory=False,
    tools=[pdf_reader_tool],
    llm=llm,
    max_iter=2,
    max_rpm=3,
    allow_delegation=False
)
