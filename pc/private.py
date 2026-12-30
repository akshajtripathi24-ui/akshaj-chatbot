"""A private chat stays in that chat. The Pi never saves one, but its search, your data download, the self-training and
"like last time" in another chat still looked through private chats that were open. Here they don't see them."""

LOOKS_AT_ALL_CHATS = ("search", "export", "stats", "stats_of", "artifacts", "picks", "_memories", "_consistency", "_train_brains")


class Open:
    """The chat keeper, without its private chats."""
    def __init__(self, real):
        object.__setattr__(self, "real", real)

    def __getattr__(self, name):
        got = getattr(self.real, name)
        return {k: c for k, c in list(got.items()) if not c.get("incognito")} if name == "chats" else got

    def __setattr__(self, name, value):
        setattr(self.real, name, value)


def install():
    import chat
    C = chat.Chat
    for name in LOOKS_AT_ALL_CHATS:
        def wrap(work):
            return lambda self, *a, **kw: work(Open(self), *a, **kw)
        setattr(C, name, wrap(getattr(C, name)))
