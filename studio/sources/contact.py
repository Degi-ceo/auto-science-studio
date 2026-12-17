"""The operator's contact for APIs that ask automated clients for one (Wikimedia, OpenAlex, Crossref)."""
from studio import config
from studio.sources.http import FetchError


def require(service: str) -> str:
    """STUDIO_CONTACT, or a FetchError: these services ask for it in every request (User-Agent, `mailto`)."""
    if not config.CONTACT:
        raise FetchError(f"STUDIO_CONTACT is not set: {service} asks automated clients for a contact address in "
                         "every request. Set it in .env (see .env.example).")
    return config.CONTACT
