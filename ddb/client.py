import logging

log = logging.getLogger(__name__)


class _AllAccess:
    """Membership sentinel: contains every entity ID. Makes all content appear owned."""

    def __contains__(self, item):
        return True

    def __bool__(self):
        return True

    def __iter__(self):
        return iter(())


class BeyondClientBase:
    async def get_accessible_entities(self, ctx, user_id, entity_type):
        return _AllAccess()

    async def get_ddb_user(self, ctx, user_id=None):
        return None

    async def close(self):
        pass
