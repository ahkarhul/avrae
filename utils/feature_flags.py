"""
Stub: LaunchDarkly removed. All flag variations return their default value.
"""

from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    import ddb.auth
    import disnake


class AsyncLaunchDarklyClient:
    def __init__(self, loop, sdk_key, *args, **kwargs):
        pass

    async def variation(self, key, user, default):
        return default

    async def variation_for_discord_user(self, key: str, user: "disnake.User", default):
        return default

    async def variation_for_ddb_user(
        self, key: str, user: Optional["ddb.auth.BeyondUser"], default, discord_id: int = None
    ):
        return default

    def close(self):
        pass
