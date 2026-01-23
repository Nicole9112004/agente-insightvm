from __future__ import annotations

import hashlib
from typing import Any, Dict, List, Optional

from models.schemas import AgentError, Asset, Finding, Severity, SourceResult, UnifiedReport


def _sha1(*parts: str) -> str:
    s = "|".join([p.strip() for p in parts if p is not None and str(p).strip() != ""])
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def _as_list(x: Any) -> List[Any]:
    if x is None:
        return []
    if isinstance(x, list):
        return x
    if isinstance(x, dict):
        if isinstance(x.get("resources"), list):
            return x["resources"]
        if isinstance(x.get("data"), list):
            return x["data"]
    return [x]


def _pick(d: Dict[str, Any], *keys: str) -> Optional[Any]:
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return None


def normalize_severity(v: Any) -> Severity:
    if v is None:
        return "unknown"
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("info", "informational"):
            return "info"
        if s == "low":
            return "low"
        if s in ("medium", "moderate"):
            return "medium"
        if s == "high":
            return "high"
        if s == "critical":
            return "critical"
        return "unknown"
    if isinstance(v, (int, float)):
        score = float(v)
        if score <= 0:
            return "info"
        if score < 4:
            return "low"
        if score < 7:
            return "medium"
        if score < 9:
            return "high"
        return "critical"
    return "unknown"


def normalize_insightvm_source(raw: Dict[str, Any]) -> SourceResult:
    res = SourceResult(source="insightvm")

    if not isinstance(raw, dict) or raw.get("error"):
        res.errors.append(AgentError(source="insightvm", message=str(raw.get("error", "Formato inválido"))))
        return res

    assets_raw = raw.get("assets")
    vulns_raw = raw.get("vulnerabilities")

    assets: List[Asset] = []
    for i, it in enumerate(_as_list(assets_raw)):
        if isinstance(it, dict):
            hostname = _pick(it, "host_name", "hostname", "name")
            os_name = _pick(it, "os", "operating_system", "os_name")

            ip = _pick(it, "ip", "ip_address", "address")
            if ip is None and isinstance(it.get("addresses"), list):
                for a in it["addresses"]:
                    if isinstance(a, dict):
                        ip = _pick(a, "ip", "ip_address", "address")
                        if ip:
                            break
                    elif isinstance(a, str):
                        ip = a
                        break

            tags: List[str] = []
            if isinstance(it.get("tags"), list):
                for t in it["tags"]:
                    if isinstance(t, str):
                        tags.append(t)
                    elif isinstance(t, dict) and t.get("name"):
                        tags.append(str(t["name"]))

            key = (str(ip) or str(hostname) or f"asset-{i}").strip()
            aid = _sha1("asset", key.lower())

            assets.append(
                Asset(
                    id=aid,
                    source="insightvm",
                    hostname=str(hostname) if hostname else None,
                    ip=str(ip) if ip else None,
                    os=str(os_name) if os_name else None,
                    tags=tags,
                    raw=it,
                )
            )
        else:
            aid = _sha1("asset", f"asset-{i}")
            assets.append(Asset(id=aid, source="insightvm", raw={"value": it}))

    findings: List[Finding] = []
    for i, it in enumerate(_as_list(vulns_raw)):
        if isinstance(it, dict):
            title = str(_pick(it, "title", "name", "summary") or "Vulnerability")
            cve = _pick(it, "cve", "cve_id")
            cvss = _pick(it, "cvss", "cvss_score", "cvssV3", "cvss_v3")
            sev = normalize_severity(_pick(it, "severity") or cvss)

            fid = _sha1("finding", str(cve) if cve else title, str(i))
            findings.append(
                Finding(
                    id=fid,
                    source="insightvm",
                    title=title,
                    cve=str(cve) if cve else None,
                    cvss=float(cvss) if isinstance(cvss, (int, float)) else None,
                    severity=sev,
                    raw=it,
                )
            )
        else:
            fid = _sha1("finding", f"finding-{i}")
            findings.append(Finding(id=fid, source="insightvm", title="Vulnerability", raw={"value": it}))

    res.assets = assets
    res.findings = findings
    res.meta = {"assets_count": len(assets), "findings_count": len(findings)}
    return res


def normalize_unified(raw_unified: Dict[str, Any]) -> Dict[str, Any]:
    report = UnifiedReport()

    insight_raw = raw_unified.get("insightvm", {}) if isinstance(raw_unified, dict) else {}
    report.insightvm = normalize_insightvm_source(insight_raw if isinstance(insight_raw, dict) else {"error": "Formato inválido"})

    return report.as_dict()
