"""Tests for Planning Applications service."""

import pytest
from unittest.mock import patch, Mock

from yield_calculator.data.planning_service import PlanningService
from yield_calculator.core.config import Config


class TestPlanningService:
    """Test cases for PlanningService."""

    def test_init_with_config(self):
        config = Config()
        service = PlanningService(config)
        assert service.config == config
        assert service.base_url == config.PLANNING_API_BASE_URL

    def test_init_without_config(self):
        service = PlanningService()
        assert service.base_url == "https://www.planning.data.gov.uk/api/v1"

    def test_get_planning_data_mock(self):
        service = PlanningService()
        result = service.get_planning_data("SW1A 1AA")

        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "local_authority" in result
        assert "development_activity_score" in result
        assert "area_classification" in result
        assert "planning_risk" in result
        assert "source" in result

    def test_analyze_planning_data_high(self):
        service = PlanningService()
        entities = [{"reference": f"P{i}"} for i in range(35)]
        result = service._analyze_planning_data(entities)

        assert result["activity_score"] == 9.0
        assert result["classification"] == "high_development"

    def test_analyze_planning_data_active(self):
        service = PlanningService()
        entities = [{"reference": f"P{i}"} for i in range(20)]
        result = service._analyze_planning_data(entities)

        assert result["activity_score"] == 7.0
        assert result["classification"] == "active_development"

    def test_analyze_planning_data_moderate(self):
        service = PlanningService()
        entities = [{"reference": f"P{i}"} for i in range(8)]
        result = service._analyze_planning_data(entities)

        assert result["activity_score"] == 5.0
        assert result["classification"] == "moderate_development"

    def test_analyze_planning_data_low(self):
        service = PlanningService()
        entities = [{"reference": "P1"}]
        result = service._analyze_planning_data(entities)

        assert result["activity_score"] == 3.0
        assert result["classification"] == "low_development"

    def test_analyze_planning_data_minimal(self):
        service = PlanningService()
        result = service._analyze_planning_data([])

        assert result["activity_score"] == 1.0
        assert result["classification"] == "minimal_development"

    @patch("yield_calculator.data.planning_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        service = PlanningService()

        result = service.get_planning_data("SW1A 1AA")
        assert "postcode" in result
        assert "note" in result
