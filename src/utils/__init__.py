"""Utility modules for loan approval system."""

from src.utils.logger import get_logger
from src.utils.data_loader import load_applicants, get_applicant_by_id, get_all_applicants

__all__ = [
    "get_logger",
    "load_applicants",
    "get_applicant_by_id",
    "get_all_applicants",
]
