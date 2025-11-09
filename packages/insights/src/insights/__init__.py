"""
LIRA Insights Package
Provides abstract interface and implementations for transcript analysis
"""
from .provider import InsightProvider
from .openai_provider import OpenAIInsightProvider

__all__ = ["InsightProvider", "OpenAIInsightProvider"]

