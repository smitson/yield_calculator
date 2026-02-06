"""Application configuration."""

import os
from typing import Optional

from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class Config(BaseSettings):
    """Application configuration using Pydantic settings."""

    # Flask configuration
    SECRET_KEY: str = Field(default_factory=lambda: os.urandom(32).hex())
    DEBUG: bool = Field(default=False)
    TESTING: bool = Field(default=False)

    # API Keys
    CRIME_API_KEY: Optional[str] = Field(default=None, alias="CRIME_API_KEY")
    PROPERTY_API_KEY: Optional[str] = Field(default=None, alias="PROPERTY_API_KEY")
    ZOOPLA_API_KEY: Optional[str] = Field(default=None, alias="ZOOPLA_API_KEY")
    EPC_API_KEY: Optional[str] = Field(default=None, alias="EPC_API_KEY")
    RIGHTMOVE_API_KEY: Optional[str] = Field(default=None, alias="RIGHTMOVE_API_KEY")
    BROADBAND_API_KEY: Optional[str] = Field(default=None, alias="BROADBAND_API_KEY")

    # API URLs
    CRIME_API_BASE_URL: str = Field(
        default="https://data.police.uk/api",
        alias="CRIME_API_BASE_URL"
    )
    PROPERTY_API_BASE_URL: str = Field(
        default="https://landregistry.data.gov.uk",
        alias="PROPERTY_API_BASE_URL"
    )
    ZOOPLA_API_BASE_URL: str = Field(
        default="https://api.zoopla.co.uk/api/v1",
        alias="ZOOPLA_API_BASE_URL"
    )
    EPC_API_BASE_URL: str = Field(
        default="https://epc.opendatacommunities.org/api/v1",
        alias="EPC_API_BASE_URL"
    )
    FLOOD_API_BASE_URL: str = Field(
        default="https://environment.data.gov.uk/flood-monitoring",
        alias="FLOOD_API_BASE_URL"
    )
    PLANNING_API_BASE_URL: str = Field(
        default="https://www.planning.data.gov.uk/api/v1",
        alias="PLANNING_API_BASE_URL"
    )
    RIGHTMOVE_API_BASE_URL: str = Field(
        default="https://api.rightmove.co.uk/api",
        alias="RIGHTMOVE_API_BASE_URL"
    )
    BROADBAND_API_BASE_URL: str = Field(
        default="https://labs-api.thinkbroadband.com",
        alias="BROADBAND_API_BASE_URL"
    )

    # Rate limiting
    RATE_LIMIT_PER_HOUR: int = Field(default=1000, alias="RATE_LIMIT_PER_HOUR")

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )