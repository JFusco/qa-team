"""Resolve named assertions once, before sealing execution authority."""

from __future__ import annotations

from collections.abc import Mapping
from ipaddress import ip_address
import re
from typing import Any
from urllib.parse import urlsplit

from ..archive import HISTORICAL_SCHEMA_VERSION
from ..core import expect_string, fail

PREDICATES = {
    "assert-visible": "visible",
    "assert-hidden": "hidden",
    "assert-enabled": "enabled",
    "assert-text": "text-equals",
    "assert-value": "value-equals",
    "assert-url": "url-equals",
}


def url_origin_and_route(value: str, path: str) -> tuple[str, str]:
    """Accept a conservative subset that round-trips through browser href."""
    if (
        not value.isascii()
        or re.search(r"""[\x00-\x20\x7f\\<>"{}^|\x60]""", value)
        or re.search(r"%(?![0-9A-Fa-f]{2})", value)
        or value.startswith("//")
    ):
        fail("ambiguous assertion URL", path)
    try:
        url = urlsplit(value)
        port = url.port
        host = url.hostname
    except ValueError:
        fail("invalid assertion URL", path)
    if any(re.fullmatch(r"(?i)(?:\.|%2e){1,2}", part) for part in url.path.split("/")):
        fail("ambiguous assertion URL path", path)
    if "'" in url.query:
        fail("escape apostrophes in assertion queries", path)
    # Keep query and fragment separators, including empty ones.
    route = url.path or "/"
    if "?" in value.split("#", 1)[0]:
        route += "?" + url.query
    if "#" in value:
        route += "#" + url.fragment
    if value.startswith("/"):
        return "", route
    if url.scheme not in ("http", "https") or not host or "@" in url.netloc or url.netloc.endswith(":") or "%" in host:
        fail("expected an absolute HTTP(S) or root-relative assertion URL", path)
    if ":" in host or re.fullmatch(r"(?:0x[0-9a-f]+|\d+)", host.rstrip(".").split(".")[-1]):
        try:
            address = ip_address(host)
        except ValueError:
            fail("ambiguous assertion IP address", path)
        host = f"[{address}]" if address.version == 6 else str(address)
    elif not re.fullmatch(r"[a-z0-9_.-]+", host):
        fail("unsupported assertion host", path)
    origin = f"{url.scheme}://{host}"
    if port is not None and port != {"http": 80, "https": 443}[url.scheme]:
        origin += f":{port}"
    return origin, route


def resolve_url(item: Mapping[str, Any], path: str, authority: Mapping[str, Any] | None = None) -> str:
    target, route = url_origin_and_route(item["target"]["value"], path)
    expected, expected_route = url_origin_and_route(item["expected"]["value"], path)
    if authority is not None:
        if not target:
            target = url_origin_and_route(authority["base_url"], path)[0]
        if not target or target not in {url_origin_and_route(origin, path)[0] for origin in authority["allowed_origins"]}:
            fail("assert-url origin is not authorized", path)
    if route != expected_route or (expected and target and expected != target):
        fail("assert-url requires the same target and expectation", path)
    return target + route


def validate_assertion(item: Mapping[str, Any], path: str, *, compiled: bool = False) -> None:
    if HISTORICAL_SCHEMA_VERSION:
        return
    expected = item["expected"]
    if "present" in expected:
        fail("presence belongs only to browser observations", path)
    action = item["action"]
    predicate = PREDICATES.get(action)
    if not predicate:
        return
    if predicate != expected["predicate"]:
        fail(f"{action} requires the {predicate} predicate", f"{path}.expected.predicate")
    value = expected["value"]
    if action in {"assert-visible", "assert-hidden"} and value is not True:
        fail("use the complementary visibility assertion", path)
    if action in {"assert-text", "assert-value"}:
        if expect_string(value, f"{path}.expected.value") != item["parameters"]["value"]:
            fail("assertion requires identical parameter and expected values", path)
    if action == "assert-url":
        url = resolve_url(item, path)
        if compiled and (url.startswith("/") or item["target"]["value"] != url or value != url):
            fail("compiled assertion requires canonical absolute URLs", path)


def check_urls(workflows, authority):
    if not HISTORICAL_SCHEMA_VERSION:
        for workflow in workflows:
            for step in workflow["steps"]:
                for item in step["execution"]:
                    if item["action"] == "assert-url":
                        resolve_url(item, "assert-url", authority)
