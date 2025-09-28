# task.py

from crewai import Task

from agents import financial_analyst, verifier
from tools import (
    search_tool,
    pdf_reader_tool,
    investment_tool,
    risk_tool,
)

# ---------------------------------------
# Task: Analyze Financial Document
# ---------------------------------------
analyze_financial_document = Task(
    description=(
        "Read the financial PDF using the FinancialDocumentReader tool "
        "(parameter: path -> {pdf_path}, default 'data/sample.pdf'). "
        "Then answer the user's query: {query}. "
        "Deliver a concise analyst-style brief: extract key KPIs (Revenue, Operating Income, "
        "Net Income, EPS if present), summarize highlights/lowlights, guidance, and segment notes. "
        "If figures are missing, state 'Not found'. "
        "Be precise and avoid speculation. Do not fabricate numbers or links."
    ),
    expected_output=(
        "Return a well-structured summary in this JSON schema:\n"
        "{\n"
        '  "company": "<string or Unknown>",\n'
        '  "period": "<quarter/year if known>",\n'
        '  "kpis": {\n'
        '    "revenue": "<string or Not found>",\n'
        '    "operating_income": "<string or Not found>",\n'
        '    "net_income": "<string or Not found>",\n'
        '    "eps": "<string or Not found>"\n'
        "  },\n"
        '  "highlights": ["<bullet>", "..."],\n'
        '  "lowlights": ["<bullet>", "..."],\n'
        '  "guidance": ["<bullet>", "..."],\n'
        '  "risks": ["<bullet>", "..."],\n'
        '  "notes": ["<optional bullets>"]\n'
        "}"
    ),
    agent=financial_analyst,
    tools=[pdf_reader_tool],
    async_execution=False,
)

# ---------------------------------------
# Task: Investment Analysis
# ---------------------------------------
investment_analysis = Task(
    description=(
        "Derive investment implications from the cleaned financial text (read via FinancialDocumentReader "
        "with path -> {pdf_path}). Optionally use web search to cross-check (no paywalled text). "
        "Summarize thesis, upside/downside drivers, basic valuation sanity (e.g., rev growth or margin trend "
        "observations from the document), and provide a balanced recommendation with confidence. "
        "No hype, no fabrications."
    ),
    expected_output=(
        "Return a concise markdown report with these sections:\n"
        "## Investment Thesis\n"
        "- <2–4 bullets>\n\n"
        "## Drivers & Catalysts\n"
        "- Upside: <bullets>\n"
        "- Downside: <bullets>\n\n"
        "## Valuation Snapshot (Document-Derived)\n"
        "- Observed trends (growth/margins/EPS): <bullets or 'Not found'>\n\n"
        "## Recommendation\n"
        "- Action: <Buy/Hold/Sell or 'Insufficient data'>\n"
        "- Timeframe: <e.g., 6–12 months>\n"
        "- Confidence: <Low/Medium/High> with 1–2 sentence rationale"
    ),
    agent=financial_analyst,
    tools=[pdf_reader_tool, search_tool, investment_tool],
    async_execution=False,
)

# ---------------------------------------
# Task: Risk Assessment
# ---------------------------------------
risk_assessment = Task(
    description=(
        "Create a risk assessment based on the financial document (read via FinancialDocumentReader "
        "with path -> {pdf_path}). Identify material risks mentioned or implied (e.g., demand, supply chain, "
        "regulatory, liquidity, FX, cyber). Rate each risk for Likelihood and Impact on a 1–5 scale and list any "
        "mitigations disclosed. Do not invent risks not supported by the text—if unclear, mark as 'Unknown'."
    ),
    expected_output=(
        "Return a JSON array where each item is:\n"
        "{\n"
        '  "name": "<risk name>",\n'
        '  "evidence": "<short quote/summary from doc or Not found>",\n'
        '  "likelihood": <1-5 or null>,\n'
        '  "impact": <1-5 or null>,\n'
        '  "mitigations": ["<bullet>", "..."]\n'
        "}"
    ),
    agent=financial_analyst,
    tools=[pdf_reader_tool, risk_tool],
    async_execution=False,
)

# ---------------------------------------
# Task: Verification (Document Type Sanity Check)
# ---------------------------------------
verification = Task(
    description=(
        "Verify whether the provided file (path -> {pdf_path}) appears to be a financial document "
        "(e.g., earnings release, quarterly update, 10-Q/10-K, investor deck). "
        "Use the FinancialDocumentReader to inspect its content. "
        "Base your decision on the presence of financial terms, sections (e.g., Revenue, Net Income, EPS, "
        "Guidance, GAAP/Non-GAAP), and contextual cues. Be conservative—if uncertain, say so."
    ),
    expected_output=(
        "{\n"
        '  "is_financial_document": <true/false>,\n'
        '  "document_type": "<e.g., Earnings Update/10-Q/Investor Presentation/Unknown>",\n'
        '  "reasons": ["<bullet>", "..."],\n'
        '  "confidence": "<Low/Medium/High>"\n'
        "}"
    ),
    agent=verifier,
    tools=[pdf_reader_tool],
    async_execution=False,
)
