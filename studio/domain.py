"""Domain profiles (PLAN_v5 3): the rules of one kind of episode, read from domains/<id>.json.

A domain says what counts as proof (the verification mode and the kinds of source it accepts), which
licences may appear, and how long a script may be in each frame format. episode.json names its domain
in meta.domain; there is no default domain.
"""
import json
from dataclasses import dataclass

from jsonschema import Draft7Validator

from studio import config

DOMAINS_DIR = config.ROOT_DIR / "domains"
SCHEMA_PATH = config.ROOT_DIR / "schemas" / "domain.schema.json"

STRICT, SOURCED, EDITORIAL = "strict_quote", "source_required", "editorial"


class DomainError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("\n".join(errors))
        self.errors = errors


def known() -> list[str]:
    return sorted(p.stem for p in DOMAINS_DIR.glob("*.json"))


def load_domain(domain_id: str) -> dict:
    """Read and check one domain profile. Raises DomainError listing every problem."""
    path = DOMAINS_DIR / f"{domain_id}.json"
    if not path.exists():
        raise DomainError([f"domain '{domain_id}' is not in domains/ (known: {', '.join(known())})"])
    d = json.loads(path.read_text(encoding="utf-8"))
    errors = [f"domains/{domain_id}.json {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
              for e in Draft7Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))).iter_errors(d)]
    if errors:
        raise DomainError(errors)
    v = d["verification"]
    if d["id"] != domain_id:
        errors.append(f"domains/{domain_id}.json: id is '{d['id']}', not the file name")
    if v["mode"] == STRICT and not v["require_quote_match"]:
        errors.append(f"domains/{domain_id}.json: strict_quote means require_quote_match is true")
    if v["mode"] == STRICT and ("wikipedia" in v["providers"] or "wikipedia" in v["lookups"]):
        errors.append(f"domains/{domain_id}.json: strict_quote takes primary sources only; Wikipedia is secondary")
    if v["mode"] != STRICT and v["require_quote_match"]:
        errors.append(f"domains/{domain_id}.json: only strict_quote matches quotes against the source text")
    vis = d["visual_policy"]
    if "pexels" in vis["providers"] and not vis["allow_stock_broll"]:
        errors.append(f"domains/{domain_id}.json: pexels is stock b-roll; it needs allow_stock_broll true")
    if "pexels" in vis["providers"] and "Pexels" not in d["licensing"]["allowed"]:
        errors.append(f"domains/{domain_id}.json: pexels needs the \"Pexels\" licence class in licensing.allowed")
    if not (config.ROOT_DIR / d["voice_profile"]).exists():
        errors.append(f"domains/{domain_id}.json: voice_profile {d['voice_profile']} does not exist")
    if errors:
        raise DomainError(errors)
    return d


def source_type(source: dict) -> str:
    """The kind of a source: its `type`, or what its fields say (a PMCID, a DOI, a URL, else a citation)."""
    if source.get("type"):
        return source["type"]
    if is_wikipedia(source):
        return "wikipedia"
    if source.get("pmcid"):
        return "europepmc"
    if source.get("doi"):
        return "doi"
    if source.get("url"):
        return "url"
    return "manual_citation"


def is_wikipedia(source: dict) -> bool:
    """A Wikipedia article, whatever `type` says (a `url` source pointing at it is still Wikipedia)."""
    from studio.sources.wikipedia import is_article_url
    return source.get("type") == "wikipedia" or is_article_url(source.get("url"))


PRIMARY, SECONDARY = "primary", "secondary"


def source_tier(source: dict) -> str:
    """primary or secondary: the source's `tier`, else secondary for Wikipedia and primary for the rest."""
    return source.get("tier") or (SECONDARY if is_wikipedia(source) else PRIMARY)


def limits(domain: dict, fmt: str) -> dict:
    """Script limits for a frame format. Raises DomainError when the domain has none for it."""
    if fmt not in domain["limits"]:
        raise DomainError([f"domain '{domain['id']}' has no limits for the {fmt} format "
                           f"(has {', '.join(domain['limits'])})"])
    return domain["limits"][fmt]


@dataclass(frozen=True)
class LicencePolicy:
    allowed: frozenset[str]     # of "PD", "CC0", "CC BY"
    allow_share_alike: bool


def licence_policy(domain: dict, meta: dict) -> LicencePolicy:
    """The domain's licences; an episode may switch share-alike on or off explicitly (meta.allow_share_alike)."""
    lic = domain["licensing"]
    return LicencePolicy(frozenset(lic["allowed"]), meta.get("allow_share_alike", lic["allow_share_alike"]))


# Where a storyboard source's picture comes from (domain visual_policy.providers).
VISUAL_PROVIDER = {
    "commons_photo": "wikimedia",
    "paper_figure": "europepmc",
    "paper_video": "europepmc",
    "manual": "manual",
    "met_object": "met",
    "pexels_photo": "pexels",
    "pexels_video": "pexels",
    "archive_video": "archive",
}
STOCK_PROVIDERS = ("pexels",)


def check_visual_sources(cast: list[dict], domain: dict) -> list[str]:
    """Every cast source comes from a provider the domain's visual_policy lists; stock only where it allows
    stock b-roll. One error per element."""
    vis = domain["visual_policy"]
    errors = []
    for el in cast:
        if "source" not in el:
            continue
        kind = el["source"]["type"]
        provider = VISUAL_PROVIDER.get(kind)
        if provider is None:
            errors.append(f"cast '{el['id']}': unknown source type {kind}")
        elif provider not in vis["providers"]:
            errors.append(f"cast '{el['id']}': a {kind} source ({provider}) is not allowed in the {domain['id']} "
                          f"domain (pictures from: {', '.join(vis['providers'])})")
        elif provider in STOCK_PROVIDERS and not vis["allow_stock_broll"]:
            errors.append(f"cast '{el['id']}': {kind} is stock b-roll, which the {domain['id']} domain does not allow")
    return errors
