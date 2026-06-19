"""
Data loading utilities for mock applicant database.
Loads sample loan applications from JSON file.
"""

import json
from pathlib import Path
from typing import Dict, List, Any
from src.utils.logger import get_logger

logger = get_logger(__name__)

def load_applicants() -> Dict[str, Any]:
    """
    Load sample applicants from JSON file.

    Returns:
        Dictionary containing applicant data
    """
    data_file = Path("data/sample_applicants.json")

    if not data_file.exists():
        logger.warning(f"Data file not found: {data_file}")
        return {"applicants": []}

    with open(data_file, 'r') as f:
        data = json.load(f)

    logger.info(f"Loaded {len(data.get('applicants', []))} sample applicants")
    return data

def get_applicant_by_id(applicant_id: str) -> Dict[str, Any] | None:
    """
    Retrieve applicant by ID from sample data.

    Args:
        applicant_id: Unique applicant identifier

    Returns:
        Applicant data dict or None if not found
    """
    data = load_applicants()
    applicants = data.get("applicants", [])

    for applicant in applicants:
        if applicant.get("applicant_id") == applicant_id:
            return applicant

    logger.warning(f"Applicant not found: {applicant_id}")
    return None

def get_all_applicants() -> List[Dict[str, Any]]:
    """
    Get all sample applicants.

    Returns:
        List of applicant dictionaries
    """
    data = load_applicants()
    return data.get("applicants", [])
