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
    if v["mode"] != STRICT and v["require_quote_match"]:
        errors.append(f"domains/{domain_id}.json: only strict_quote matches quotes against the source text")
    if not (config.ROOT_DIR / d["voice_profile"]).exists():
        errors.append(f"domains/{domain_id}.json: voice_profile {d['voice_profile']} does not exist")
    if errors:
        raise DomainError(errors)
    return d


def source_type(source: dict) -> str:
    """The kind of a source: its `type`, or what its fields say (a PMCID, a DOI, a URL, else a citation)."""
    if source.get("type"):
        return source["type"]
    if source.get("pmcid"):
        return "europepmc"
    if source.get("doi"):
        return "doi"
    if source.get("url"):
        return "url"
    return "manual_citation"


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
