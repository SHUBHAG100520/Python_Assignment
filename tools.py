# tools.py

import os
import re
from typing import Optional

from dotenv import load_dotenv
load_dotenv()  # expects SERPER_API_KEY in your .env for SerperDevTool

# CrewAI tool base + Serper search
from crewai_tools import BaseTool
from crewai_tools.tools.serper_dev_tool import SerperDevTool

# PDF loader (LangChain community package)
from langchain_community.document_loaders import PyPDFLoader


# -----------------------------
# Web Search Tool (Serper)
# -----------------------------
# Requires SERPER_API_KEY in environment (.env)
search_tool = SerperDevTool()


# -----------------------------
# Financial Document Reader Tool
# -----------------------------
class FinancialDocumentTool(BaseTool):
    """
    Reads a PDF from a given path and returns a single cleaned string
    of its contents. Use this to ingest financial reports before analysis.
    """
    name: str = "FinancialDocumentReader"
    description: str = (
        "Read a PDF from a local path and return cleaned plain text. "
        "Use this before investment or risk analysis. "
        "Parameters: path (str) -> filesystem path to the PDF."
    )

    def _run(self, path: str = "data/sample.pdf") -> str:
        # Validate
        if not isinstance(path, str) or not path.strip():
            raise ValueError("Invalid 'path'. Provide a non-empty string path to a PDF file.")
        if not os.path.exists(path):
            raise FileNotFoundError(f"PDF not found at '{path}'. Check the path and try again.")

        # Load pages
        loader = PyPDFLoader(path)
        docs = loader.load()  # List[Document], each has .page_content

        # Normalize & concatenate
        parts = []
        for d in docs:
            content = (d.page_content or "")
            # Normalize whitespace/newlines
            content = content.replace("\r\n", "\n").replace("\r", "\n")
            content = re.sub(r"[ \t]+", " ", content)          # collapse spaces/tabs
            content = re.sub(r"\n{2,}", "\n", content)         # collapse multiple newlines
            content = re.sub(r"[ \t]*\n[ \t]*", "\n", content) # trim spaces around newlines
            content = content.strip()
            if content:
                parts.append(content)

        full_report = "\n\n".join(parts).strip()
        return full_report if full_report else "No readable text was extracted from the PDF."

    async def _arun(self, path: str = "data/sample.pdf") -> str:
        # Async wrapper if your agents call tools asynchronously
        return self._run(path)


pdf_reader_tool = FinancialDocumentTool()


# -----------------------------
# Investment Analysis Tool (baseline)
# -----------------------------
class InvestmentTool(BaseTool):
    """
    Very lightweight investment analysis placeholder.
    Cleans text and returns a structured stub where you can add KPIs later.
    """
    name: str = "InvestmentAnalysis"
    description: str = (
        "Analyze cleaned financial document text and return a brief, structured summary. "
        "Parameters: financial_document_data (str)."
    )

    def _run(self, financial_document_data: str) -> str:
        if not isinstance(financial_document_data, str) or not financial_document_data.strip():
            raise ValueError("Provide non-empty financial_document_data (string).")

        text = financial_document_data

        # Light normalization similar to reader (idempotent if already cleaned)
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{2,}", "\n", text).strip()

        # Extremely simple signals (you can extend with real parsing later)
        # Try to find some common KPIs if present as plain numbers
        def find_first(pattern: str) -> Optional[str]:
            m = re.search(pattern, text, flags=re.IGNORECASE)
            return m.group(1).strip() if m else None

        revenue = find_first(r"\b(revenue|total revenue|net sales)\D{0,20}([\d,\.]+)")
        net_income = find_first(r"\b(net income|profit)\D{0,20}([\d,\.]+)")
        eps = find_first(r"\bEPS\D{0,20}([\d\.\-]+)")

        lines = [
            "Investment Analysis (baseline):",
            "- Summary: This is a baseline analysis. Consider enhancing with parsing of tables/notes.",
            f"- Detected Revenue: {revenue or 'N/A'}",
            f"- Detected Net Income: {net_income or 'N/A'}",
            f"- Detected EPS: {eps or 'N/A'}",
            "- Next Steps: Add proper KPI extraction, YoY/QoQ diffs, margin analysis, guidance parsing."
        ]
        return "\n".join(lines)

    async def _arun(self, financial_document_data: str) -> str:
        return self._run(financial_document_data)


investment_tool = InvestmentTool()


# -----------------------------
# Risk Assessment Tool (baseline)
# -----------------------------
class RiskTool(BaseTool):
    """
    Lightweight risk assessment placeholder.
    Scans text for common risk terms and returns a simple checklist.
    """
    name: str = "RiskAssessment"
    description: str = (
        "Create a simple risk assessment from financial text. "
        "Parameters: financial_document_data (str)."
    )

    RISK_KEYWORDS = [
        "liquidity risk", "credit risk", "market risk", "currency risk",
        "supply chain", "litigation", "lawsuit", "regulatory", "going concern",
        "volatility", "cybersecurity", "geopolitical", "commodity", "interest rate"
    ]

    def _run(self, financial_document_data: str) -> str:
        if not isinstance(financial_document_data, str) or not financial_document_data.strip():
            raise ValueError("Provide non-empty financial_document_data (string).")

        text = financial_document_data.lower()

        hits = []
        for kw in self.RISK_KEYWORDS:
            if kw in text:
                hits.append(kw)

        lines = [
            "Risk Assessment (baseline):",
            f"- Signals found: {', '.join(sorted(set(hits))) if hits else 'None detected'}",
            "- Note: This is keyword-based. Improve by scoring (materiality/likelihood/impact) and section-aware parsing."
        ]
        return "\n".join(lines)

    async def _arun(self, financial_document_data: str) -> str:
        return self._run(financial_document_data)


risk_tool = RiskTool()
