"""
DDB entitlements have been removed from this fork. Only ``BeyondClientBase``
remains; it returns ``None`` from every query so callers that already handle
unlinked users behave as if no Discord user is linked to D&D Beyond.
"""

import logging

log = logging.getLogger(__name__)


class BeyondClientBase:
    """No-op client used in place of the upstream ``BeyondClient``."""

    async def get_accessible_entities(self, ctx, user_id, entity_type):
        return None

    async def get_ddb_user(self, ctx, user_id=None, auth_v1: bool = False):
        return None

    async def close(self):
        pass
