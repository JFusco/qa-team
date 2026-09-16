"""QA-owned Jira Cloud attachment client; credentials stay in environment and memory."""
from __future__ import annotations

import base64
import http.client
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Mapping


class JiraApiError(Exception):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> None:
        # Never forward Basic authentication to a redirect destination.
        return None


def site_origin(value: str) -> str:
    parsed = urllib.parse.urlsplit(value)
    if (parsed.scheme != "https" or parsed.username or parsed.password or parsed.port
            or parsed.path not in {"", "/"} or parsed.query or parsed.fragment
            or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.atlassian\.net", parsed.hostname or "")):
        raise ValueError("Use an HTTPS Jira Cloud site origin without a path, port, or credentials")
    return f"https://{parsed.hostname}"


def issue_destination(url: str) -> tuple[str, str]:
    parsed = urllib.parse.urlsplit(url)
    site = site_origin(f"{parsed.scheme}://{parsed.netloc}")
    match = re.fullmatch(r"/browse/([A-Z][A-Z0-9_]*-[1-9][0-9]*)", parsed.path)
    if not match or parsed.query or parsed.fragment:
        raise ValueError("Use the exact canonical Jira browse URL")
    return site, match[1]


def numeric_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]*", value):
        raise ValueError("Jira identity must use a positive numeric ID")
    return value


class JiraApi:
    def __init__(self, site: str, email: str, token: str, *, cloud_id: str | None = None,
                 opener: Any = None):
        self.site = site_origin(site)
        if (not email or not token or ":" in email
                or any(char in email + token for char in "\r\n")):
            raise ValueError("Jira account email and API token must be configured")
        if cloud_id is not None and not re.fullmatch(
                r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}", cloud_id):
            raise ValueError("Invalid Atlassian cloud ID")
        self.base = (f"https://api.atlassian.com/ex/jira/{cloud_id}" if cloud_id else self.site) + "/rest/api/3/"
        self._gateway = cloud_id is not None
        self._authorization = "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode("ascii")
        self._opener = opener or urllib.request.build_opener(NoRedirect())

    @classmethod
    def from_environment(cls, site: str, *, cloud_id: str | None = None,
                         environment: Mapping[str, str] | None = None) -> JiraApi:
        env = os.environ if environment is None else environment
        configured = env.get("ATLASSIAN_SITE_URL")
        if not configured and env.get("ATLASSIAN_SITE_NAME"):
            configured = f"https://{env['ATLASSIAN_SITE_NAME']}.atlassian.net"
        if not configured or site_origin(configured) != site_origin(site):
            raise ValueError("Requested Jira site does not match ATLASSIAN_SITE_URL / ATLASSIAN_SITE_NAME")
        return cls(site, env.get("ATLASSIAN_USER_EMAIL", ""),
                   env.get("ATLASSIAN_API_TOKEN") or env.get("JIRA_API_TOKEN", ""), cloud_id=cloud_id)

    def _request(self, method: str, relative: str, *, data: bytes | None = None,
                 content_type: str | None = None) -> Any:
        # Callers construct all relative paths; no arbitrary URLs or raw credentials in arguments.
        if not re.fullmatch(r"[a-zA-Z0-9_/?=&%,.\-]+", relative):
            raise ValueError("Invalid Jira API resource")
        headers = {"Authorization": self._authorization, "Accept": "application/json"}
        if content_type:
            headers.update({"Content-Type": content_type, "X-Atlassian-Token": "no-check"})
        request = urllib.request.Request(self.base + relative, data=data, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=30) as response:
                if getattr(response, "status", None) == 204:
                    return None
                raw = response.read(16 * 1024 * 1024 + 1)
                if len(raw) > 16 * 1024 * 1024:
                    raise JiraApiError("Jira response exceeded the response limit")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            raise JiraApiError(f"Jira API returned HTTP {exc.code}; no automatic retry", exc.code) from None
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException):
            raise JiraApiError("Jira API connection failed or timed out; reconcile any attempted upload") from None
        except (ValueError, UnicodeError):
            raise JiraApiError("Jira API returned an invalid JSON response; reconcile any attempted upload") from None

    def authenticate(self) -> None:
        account = self._request("GET", "myself")
        if not isinstance(account, dict) or not account.get("accountId") or account.get("active") is not True:
            raise JiraApiError("Jira API authentication did not verify an active account")
        if self._gateway:
            info = self._request("GET", "serverInfo")
            if not isinstance(info, dict) or site_origin(info.get("baseUrl", "")) != self.site:
                raise JiraApiError("Atlassian cloud ID does not resolve to the configured Jira site")

    def read_issue(self, issue_id: str, fields: list[str]) -> dict[str, Any]:
        if any(not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", field) for field in fields):
            raise ValueError("Invalid Jira field identifier")
        query = urllib.parse.urlencode({"fields": ",".join(sorted(set(fields)))})
        result = self._request("GET", f"issue/{numeric_id(issue_id)}?{query}")
        if not isinstance(result, dict) or not isinstance(result.get("fields"), dict):
            raise JiraApiError("Jira issue response is incomplete")
        return result

    def upload_limit(self, issue_id: str) -> int:
        settings = self._request("GET", "attachment/meta")
        permissions = self._request("GET", "mypermissions?" + urllib.parse.urlencode({
            "issueId": numeric_id(issue_id), "permissions": "BROWSE_PROJECTS,CREATE_ATTACHMENTS",
        }))
        if not isinstance(settings, dict) or settings.get("enabled") is not True:
            raise JiraApiError("Jira attachments are disabled or settings could not be verified")
        limit = settings.get("uploadLimit")
        if type(limit) is not int or limit <= 0:
            raise JiraApiError("Jira attachment size limit could not be verified")
        for permission in ("BROWSE_PROJECTS", "CREATE_ATTACHMENTS"):
            if (not isinstance(permissions, dict)
                    or permissions.get("permissions", {}).get(permission, {}).get("havePermission") is not True):
                raise JiraApiError(f"Jira permission {permission} was not granted for this issue")
        return limit

    def upload_image(self, issue_id: str, filename: str, mime_type: str, data: bytes) -> Any:
        if (not re.fullmatch(r"qa-[A-Za-z0-9_-]+-[0-9a-f]{64}\.(png|jpg|webp)", filename)
                or mime_type not in {"image/png", "image/jpeg", "image/webp"}):
            raise ValueError("Upload must use a prepared screenshot filename and image type")
        boundary = "jira-qa-" + uuid.uuid4().hex
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{filename}"\r\n'
                f"Content-Type: {mime_type}\r\n\r\n").encode("ascii") + data + f"\r\n--{boundary}--\r\n".encode("ascii")
        return self._request("POST", f"issue/{numeric_id(issue_id)}/attachments", data=body,
                             content_type=f"multipart/form-data; boundary={boundary}")
