"""Regression coverage for the Audi Korea regional client."""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.vag_connect.cariad.api.audi import AudiClient
from custom_components.vag_connect.cariad.api.audi_kr import AudiKRClient
from custom_components.vag_connect.cariad.api.factory import CariadClientFactory
from custom_components.vag_connect.cariad.api.vw_eu import _BFF_CONFIRM_ATTEMPTS


def test_kr_factory_and_confirm_timeout_default() -> None:
    kr = CariadClientFactory.create("audi", None, "e@example.com", "pw", country="kr")
    eu = CariadClientFactory.create("audi", None, "e@example.com", "pw")
    assert isinstance(kr, AudiKRClient)
    assert type(eu) is AudiClient
    assert kr._confirm_attempts == eu._confirm_attempts == _BFF_CONFIRM_ATTEMPTS
    assert kr._garage_base() == "https://ap.bff.cariad.digital"
    assert kr._auth._get_token_endpoint() == (
        "https://ap.bff.cariad.digital/auth/v1/idk/oidc/token"
    )
    assert kr._engine_base() == "https://ap.bff.cariad.digital/vehicle/v1/engine"


@pytest.mark.asyncio
@pytest.mark.parametrize("client_cls, region", [(AudiKRClient, "ap"), (AudiClient, "emea")])
async def test_azs_exchange_preserves_region_and_token_override(client_cls, region) -> None:
    session = MagicMock()
    response = MagicMock(status=200)
    response.json = AsyncMock(return_value={"access_token": "AZS"})
    session.post.return_value.__aenter__.return_value = response
    client = client_cls(session, "e@example.com", "pw")
    assert await client._exchange_azs_token(token="ID-TOKEN") == "AZS"
    args, kwargs = session.post.call_args
    assert args[0] == f"https://{region}.bff.cariad.digital/login/v1/audi/token"
    assert kwargs["json"]["token"] == "ID-TOKEN"
