#!/usr/bin/env python3
"""Decide what an image publish run may write for a release, so a rerun never rebuilds over it.

Usage: published-release.py X.Y.Z >> "$GITHUB_OUTPUT"

Prints `digest=` (the digest already published, empty for a first publication) and `aliases=`
(the rolling X.Y and X tags a rerun should point at that digest: only those this version is the
newest release for, and only if they do not already). Any doubt is a non-zero exit, never an
empty digest: an empty digest tells the caller to build and push.

Environment: REGISTRY_HOST (a Forgejo host name), REPOSITORY (owner/name), and PACKAGE_TOKEN,
which must be able to read the owner's packages. IMAGE overrides the image path when it differs
from REPOSITORY.
"""

import base64
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
ROLLING = re.compile(r"(0|[1-9]\d*)(?:\.(0|[1-9]\d*))?")
TOKEN = re.compile(r"[A-Za-z0-9._~+/=-]+")
IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*(?:/[a-z0-9][a-z0-9_.-]*)+")
HOST = re.compile(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?::\d+)?")
MAX_BYTES = 8 * 1024 * 1024
MAX_PAGES = 100
ACCEPT = ", ".join((
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
))


def numbered(tag):
    match = SEMVER.fullmatch(tag)
    return tuple(map(int, match.groups())) if match else None


def rolling(tag):
    match = ROLLING.fullmatch(tag)
    return tuple(int(part) for part in match.groups() if part is not None) if match else None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """urllib would send the Authorization header on to whatever host a redirect names."""

    def redirect_request(self, *_args, **_kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


class Registry:
    def __init__(self, host, image, token):
        if not HOST.fullmatch(host):
            raise ValueError("REGISTRY_HOST is not a host name")
        if not IMAGE.fullmatch(image):
            raise ValueError("the image must be owner/name")
        # http.client quotes a header it rejects in the exception, so a bad token never gets there.
        if not TOKEN.fullmatch(token):
            raise ValueError("PACKAGE_TOKEN is empty or malformed")
        self.host, self.image, self.token = host, image, token
        self.owner, self.name = image.split("/", 1)
        self.bearer = None

    def get(self, target, authorization, accept):
        """(status, body, headers). 404 is returned; every other failure raises."""
        request = urllib.request.Request(f"https://{self.host}{target}",
                                         headers={"Authorization": authorization, "Accept": accept})
        for attempt in range(3):
            try:
                with OPENER.open(request, timeout=30) as response:
                    body = response.read(MAX_BYTES + 1)
                    if len(body) > MAX_BYTES:
                        raise RuntimeError(f"GET {target}: response is too large")
                    return response.status, body, response.headers
            except urllib.error.HTTPError as error:
                if error.code == 404:
                    return 404, error.read(MAX_BYTES), error.headers
                if error.code < 500 or attempt == 2:
                    raise RuntimeError(f"GET {target}: HTTP {error.code}") from None
            except OSError:
                if attempt == 2:
                    raise RuntimeError(f"GET {target}: transport failure") from None
            time.sleep(attempt + 1)
        raise RuntimeError(f"GET {target}: retries exhausted")

    def inventory(self):
        """Every tag and digest the package has. The owner's package list is the authority: a
        registry 401 or 404 can come from a token with reduced access."""
        versions = set()
        for page in range(1, MAX_PAGES + 1):
            query = urllib.parse.urlencode({"type": "container", "q": self.name,
                                            "page": page, "limit": 50})
            status, body, _ = self.get(f"/api/v1/packages/{self.owner}?{query}",
                                       "token " + self.token, "application/json")
            rows = json.loads(body) if status == 200 else None
            if not isinstance(rows, list):
                raise RuntimeError(f"package inventory page {page} is unreadable (HTTP {status})")
            if not rows:
                return versions
            for row in rows:
                if row["name"] != self.name or row["type"] != "container":
                    continue
                if row["version"] in versions:
                    raise RuntimeError("the package inventory repeats a version across pages")
                versions.add(row["version"])
        raise RuntimeError("the package inventory did not end; refusing to read it as complete")

    def digest(self, tag):
        """The digest a tag names, or None when the registry has no such tag."""
        if self.bearer is None:
            basic = base64.b64encode(f"publish:{self.token}".encode()).decode()
            query = urllib.parse.urlencode({"service": "container_registry",
                                            "scope": f"repository:{self.image}:pull"})
            status, body, _ = self.get(f"/v2/token?{query}", "Basic " + basic, "application/json")
            if status != 200:
                raise RuntimeError(f"registry token: HTTP {status}")
            bearer = json.loads(body)["token"]
            if not isinstance(bearer, str) or not TOKEN.fullmatch(bearer):
                raise RuntimeError("the registry returned an unusable token")
            self.bearer = bearer
        status, body, headers = self.get(f"/v2/{self.image}/manifests/{tag}",
                                         "Bearer " + self.bearer, ACCEPT)
        if status == 404:
            # Only the registry's own answer proves absence; a proxy or a hidden owner also says 404.
            if not self.reports_unknown(body):
                raise RuntimeError(f"{tag}: HTTP 404 without the registry's unknown-manifest error")
            return None
        own = "sha256:" + hashlib.sha256(body).hexdigest()
        if headers.get("Docker-Content-Digest") != own:
            raise RuntimeError(f"{tag}: the manifest digest does not match its content")
        return own


    @staticmethod
    def reports_unknown(body):
        try:
            errors = json.loads(body)["errors"]
            return any(error["code"] in {"MANIFEST_UNKNOWN", "NAME_UNKNOWN"} for error in errors)
        except (ValueError, KeyError, TypeError):
            return False


def refuse_lost_release(registry, own, tags):
    """A rolling tag outlives the numbered tag it was pushed with, so it can prove that this
    release or a newer one was published even when no numbered tag says so."""
    for tag in sorted(tags):
        alias = rolling(tag)
        if alias is None or alias < own[:len(alias)]:
            continue
        if alias == own[:len(alias)]:
            digest = registry.digest(tag)
            older = [other for other in tags
                     if (numbered(other) or own) < own and numbered(other)[:len(alias)] == alias]
            if any(registry.digest(other) == digest for other in older):
                continue
        raise RuntimeError(f"no numbered release accounts for the rolling tag {tag}: this version "
                           "or a newer one may have been published; release a new version")


def plan(registry, version):
    own = numbered(version)
    if own is None:
        raise ValueError(f"{version!r} is not a numbered release")
    tags = registry.inventory()
    releases = [release for release in map(numbered, tags) if release]
    digest = registry.digest(version)
    if (version in tags) != (digest is not None):
        raise RuntimeError(f"{version}: the package inventory and the registry disagree")
    if digest is None:
        # Retention deletes old numbered images but not their Git tags, whose jobs can still be
        # rerun. Rebuilding one would also move the rolling tags back.
        if any(release > own for release in releases):
            raise RuntimeError(f"{version} is absent but a newer release exists: retention "
                               "removed it, or it was never published; release a new version")
        refuse_lost_release(registry, own, tags)
        return "", []
    aliases = []
    for alias, width in ((f"{own[0]}.{own[1]}", 2), (str(own[0]), 1)):
        if any(release[:width] == own[:width] and release > own for release in releases):
            continue
        if registry.digest(alias) != digest:
            aliases.append(alias)
    return digest, aliases


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: published-release.py X.Y.Z")
    image = os.environ.get("IMAGE") or os.environ["REPOSITORY"]
    try:
        digest, aliases = plan(
            Registry(os.environ["REGISTRY_HOST"], image, os.environ["PACKAGE_TOKEN"]), argv[1])
    except (RuntimeError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"published-release: {error}")
    print("digest=" + digest)
    print("aliases=" + " ".join(aliases))


if __name__ == "__main__":
    main(sys.argv)
