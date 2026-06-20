"""
MCP Server: ApplicantDB

Provides read/write access to applicant data.
Exposes tools for:
  - Get applicant by ID
  - Get all applicants
  - Update applicant
  - Add new applicant
"""

from typing import Any, Dict, List
import json
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ApplicantDBServer:
    """
    MCP server for applicant data management.

    Simulates a database but uses JSON file for persistence.
    """

    def __init__(self, data_file: str = "data/sample_applicants.json"):
        """
        Initialize the database server.

        Args:
            data_file: Path to applicant data file
        """
        self.logger = logger
        self.data_file = Path(data_file)
        self.applicants = self._load_applicants()

    def _load_applicants(self) -> Dict[str, Dict[str, Any]]:
        """
        Load applicants from JSON file.

        Returns:
            Dictionary of applicant ID -> applicant data
        """
        try:
            if self.data_file.exists():
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    # Handle wrapped data ({"applicants": [...]})
                    if isinstance(data, dict) and "applicants" in data:
                        apps = data["applicants"]
                    elif isinstance(data, list):
                        apps = data
                    else:
                        return data
                    # Convert list to dict for easier lookup
                    return {app.get("applicant_id"): app for app in apps}
            else:
                self.logger.warning(f"Data file not found: {self.data_file}")
                return {}
        except Exception as e:
            self.logger.error(f"Error loading applicants: {str(e)}")
            return {}

    def _save_applicants(self) -> None:
        """Save applicants to JSON file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(list(self.applicants.values()), f, indent=2)
            self.logger.debug(f"Saved {len(self.applicants)} applicants")
        except Exception as e:
            self.logger.error(f"Error saving applicants: {str(e)}")

    def get_applicant(self, applicant_id: str) -> Dict[str, Any]:
        """
        Get applicant by ID.

        Args:
            applicant_id: Applicant ID

        Returns:
            Applicant data or error message
        """
        self.logger.info(f"Getting applicant: {applicant_id}")

        if applicant_id not in self.applicants:
            self.logger.warning(f"Applicant not found: {applicant_id}")
            return {"error": f"Applicant {applicant_id} not found"}

        return self.applicants[applicant_id]

    def get_all_applicants(self) -> Dict[str, Any]:
        """
        Get all applicants.

        Returns:
            List of all applicants
        """
        self.logger.info(f"Getting all applicants ({len(self.applicants)} total)")
        return {
            "total": len(self.applicants),
            "applicants": list(self.applicants.values())
        }

    def update_applicant(
        self,
        applicant_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update applicant data.

        Args:
            applicant_id: Applicant ID
            updates: Fields to update

        Returns:
            Updated applicant data or error
        """
        self.logger.info(f"Updating applicant: {applicant_id}")

        if applicant_id not in self.applicants:
            return {"error": f"Applicant {applicant_id} not found"}

        # Update fields
        self.applicants[applicant_id].update(updates)
        self._save_applicants()

        return {
            "status": "updated",
            "applicant": self.applicants[applicant_id]
        }

    def add_applicant(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add new applicant.

        Args:
            applicant_data: New applicant data

        Returns:
            Created applicant data or error
        """
        applicant_id = applicant_data.get("applicant_id")

        if not applicant_id:
            return {"error": "applicant_id is required"}

        if applicant_id in self.applicants:
            return {"error": f"Applicant {applicant_id} already exists"}

        self.logger.info(f"Adding applicant: {applicant_id}")
        self.applicants[applicant_id] = applicant_data
        self._save_applicants()

        return {
            "status": "created",
            "applicant": applicant_data
        }

    def get_applicants_by_criteria(
        self,
        employment_type: str = None,
        min_income: float = None,
        max_income: float = None
    ) -> Dict[str, Any]:
        """
        Get applicants matching criteria.

        Args:
            employment_type: Filter by employment type
            min_income: Minimum income
            max_income: Maximum income

        Returns:
            List of matching applicants
        """
        self.logger.info("Searching applicants by criteria")

        results = []
        for applicant in self.applicants.values():
            # Check employment type
            if employment_type and applicant.get("employment_type") != employment_type:
                continue

            # Check income range
            income = applicant.get("income", 0)
            if min_income and income < min_income:
                continue
            if max_income and income > max_income:
                continue

            results.append(applicant)

        return {
            "total": len(results),
            "criteria": {
                "employment_type": employment_type,
                "min_income": min_income,
                "max_income": max_income
            },
            "results": results
        }


def create_applicant_db_server(data_file: str = "data/sample_applicants.json") -> ApplicantDBServer:
    """
    Factory function to create ApplicantDBServer.

    Args:
        data_file: Path to applicant data file

    Returns:
        ApplicantDBServer instance
    """
    return ApplicantDBServer(data_file)
