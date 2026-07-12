"""Deterministic, point-in-time and fail-closed Trading-Agent-KB v2 engine."""
from datetime import datetime, timedelta
from functools import lru_cache
from math import isfinite
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

import yaml
from .validation import validate_output, validate_snapshot

ROOT = Path(__file__).resolve().parents[1]

@lru_cache(maxsize=None)
def _config(name: str) -> Dict[str, Any]:
    value = yaml.safe_load((ROOT / "rules" / "v2" / name).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("rule configuration is not an object")
    return value


def _dt(value: str) -> datetime:
    """Parse all RFC3339 spellings admitted by the schema, including t/z."""
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    if len(text) > 10 and text[10] in ("t", "T"):
        text = text[:10] + "T" + text[11:]
    result = datetime.fromisoformat(text)
    if result.tzinfo is None:
        raise ValueError("RFC3339 timestamp must include an offset")
    return result


def score_signals(asserted_signal_ids: Iterable[Any]) -> int:
    """Score known semantics once per ID/evidence/exclusivity group and apply caps."""
    scoring = _config("scoring.yaml")
    selected: List[str] = []
    seen_ids, seen_evidence, seen_groups = set(), set(), set()
    for item in asserted_signal_ids:
        if isinstance(item, Mapping):
            sid = item.get("signal_id")
            evidence = item.get("evidence_id")
            group = item.get("exclusivity_group")
        else:
            sid, evidence, group = item, None, None
        if sid in seen_ids or (evidence and evidence in seen_evidence) or (group and group in seen_groups):
            continue
        seen_ids.add(sid)
        if evidence: seen_evidence.add(evidence)
        if group: seen_groups.add(group)
        selected.append(sid)
    asserted = set(selected)
    score = 0
    for group in scoring["groups"]:
        score += min(sum(s["points"] for s in group["signals"] if s["id"] in asserted), group["cap"])
    return min(score, scoring["maximum_score"])


def quality_band(score: int) -> str:
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        raise ValueError("score must be an integer from 0 through 100")
    for band in _config("scoring.yaml")["bands"]:
        if score >= band["min_inclusive"] and ("max_exclusive" not in band or score < band["max_exclusive"]) and ("max_inclusive" not in band or score <= band["max_inclusive"]):
            return band["id"]
    raise ValueError("score is not covered by configured bands")


def _base(snapshot: Any, trust_identity: bool = False) -> Dict[str, Any]:
    source = snapshot if trust_identity and isinstance(snapshot, dict) else {}
    return {"schema_version":"2.0.0", "snapshot_id":source.get("snapshot_id","unknown"),
            "decision_time":source.get("decision_time","1970-01-01T00:00:00Z")}


def _no_trade(snapshot: Any, veto: str, passed: List[str], score: int = 0, trust_identity: bool = True) -> Dict[str, Any]:
    out = _base(snapshot, trust_identity)
    out.update(decision="NO_TRADE", setup_quality_score=score, quality_band="reject",
               rules_passed=passed, rules_failed=[veto], vetoes=[veto], warnings=[],
               explanation=f"Decision rejected by {veto}; lower-priority rules were not evaluated.")
    return out


def _known_signal_ids() -> set:
    return {s["id"] for g in _config("scoring.yaml")["groups"] for s in g["signals"]} | {"closed_bar_confirmation", "stop_outside_noise"}


def _event_blocked(snapshot: Dict[str, Any]) -> bool:
    now = _dt(snapshot["decision_time"])
    windows = _config("calendar.yaml")["blackout_windows_minutes"]
    for event in snapshot["calendar"]["events"]:
        if snapshot["instrument"] not in event["affected_instrument_ids"]:
            continue
        lifecycle = event["lifecycle"]
        if lifecycle == "cancelled":
            continue
        if lifecycle == "active":
            return True
        window = windows[f"tier_{event['tier']}"]
        if lifecycle == "scheduled":
            anchor = _dt(event["scheduled_at"]); start = anchor-timedelta(minutes=window["pre"])
        elif lifecycle == "released":
            anchor = _dt(event["released_at"]); start = anchor
        elif lifecycle == "revised":
            anchor = _dt(event["revised_at"]); start = anchor
        else:
            return True
        if start <= now <= anchor + timedelta(minutes=window["post"]):
            return True
    return False


def _gate(snapshot: Dict[str, Any]) -> Tuple[Optional[str], List[str], Optional[Tuple[float,float]]]:
    passed: List[str] = []
    if validate_snapshot(snapshot): return "INPUT_SCHEMA_INVALID", passed, None
    passed.append("INPUT_SCHEMA_VALID")
    now, as_of = _dt(snapshot["decision_time"]), _dt(snapshot["as_of"])
    sources = snapshot["sources"]
    feeds = [s["feed"] for s in sources]
    if len(feeds) != len(set(feeds)): return "DUPLICATE_SOURCE_ID", passed, None
    by_feed = {s["feed"]:s for s in sources}
    required = set(_config("data_quality.yaml")["required_feeds"])
    if not required <= set(by_feed) or any(by_feed[f]["status"] in {"missing","error"} for f in required) or any(s["mandatory"] and s["status"] in {"missing","error"} for s in sources):
        return "MANDATORY_FEED_MISSING", passed, None
    passed.append("MANDATORY_FEEDS_PRESENT")
    mandatory = [s for s in sources if s["mandatory"] or s["feed"] in required]
    if any(s["status"] == "stale" or (now-_dt(s["observed_at"])).total_seconds() > s["ttl_seconds"] for s in mandatory): return "MANDATORY_FEED_STALE", passed, None
    passed.append("MANDATORY_FEEDS_FRESH")
    q=snapshot["data_quality"]
    if q["clock_skew_seconds"] > q["max_clock_skew_seconds"]: return "CLOCK_SKEW_EXCEEDED",passed,None
    passed.append("CLOCK_SKEW_VALID")
    if not q["complete"] or q["partial"] or any(s["status"]=="partial" for s in mandatory): return "PARTIAL_SNAPSHOT",passed,None
    passed.append("SNAPSHOT_COMPLETE")
    if snapshot["calendar"]["status"] != "current": return "CALENDAR_MISSING_OR_STALE",passed,None
    passed.append("CALENDAR_CURRENT")
    if _event_blocked(snapshot): return "EVENT_BLACKOUT_ACTIVE",passed,None
    passed.append("EVENT_WINDOW_CLEAR")

    bars=snapshot["bars"]; ids=[b["bar_id"] for b in bars]
    if len(ids)!=len(set(ids)): return "DUPLICATE_BAR_ID",passed,None
    meta=snapshot["instrument_metadata"]; tick=meta["tick_size"]
    if meta["instrument_id"] != snapshot["instrument"]: return "INVALID_INSTRUMENT_METADATA",passed,None
    last_by_tf={}
    for b in bars:
        if b["source_feed"] not in by_feed or _dt(b["open_time"]) >= _dt(b["close_time"]): return "INVALID_BAR_DATA",passed,None
        if not (b["low"] <= min(b["open"],b["close"]) <= max(b["open"],b["close"]) <= b["high"]): return "INVALID_BAR_DATA",passed,None
        if any(abs(round(v/tick)-v/tick)>1e-6 for v in (b["open"],b["high"],b["low"],b["close"])): return "INVALID_BAR_DATA",passed,None
        ot=_dt(b["open_time"])
        if b["timeframe"] in last_by_tf and ot <= last_by_tf[b["timeframe"]]: return "INVALID_BAR_DATA",passed,None
        last_by_tf[b["timeframe"]]=ot
    bar_by_id={b["bar_id"]:b for b in bars}
    signals=snapshot["signals"]; sids=[s["signal_id"] for s in signals]
    if len(sids)!=len(set(sids)): return "DUPLICATE_SIGNAL_ID",passed,None
    if any(sid not in _known_signal_ids() for sid in sids): return "UNKNOWN_SIGNAL_ID",passed,None
    candidate=snapshot.get("candidate_trade")
    # Dependency vetoes have an explicit normative order. Closure is checked
    # across all available referenced bars before missing references are
    # reported, so signal iteration order cannot change veto priority.
    dependencies=[d for s in signals for d in s["bar_dependencies"]]
    known_dependencies=[d for d in dependencies if d in bar_by_id]
    if any(not bar_by_id[d]["is_closed"] or _dt(bar_by_id[d]["close_time"])>as_of for d in known_dependencies): return "UNCLOSED_BAR",passed,None
    if any(s["source_feed"] not in by_feed or any(d not in by_feed for d in s["source_dependencies"]) for s in signals) or len(known_dependencies) != len(dependencies): return "UNKNOWN_SIGNAL_DEPENDENCY",passed,None
    for s in signals:
        if s["warmup"]["completed"] < s["warmup"]["required"]: return "INCOMPLETE_SIGNAL_WARMUP",passed,None
        if candidate and s["value"] is True and s["direction"] not in {"NEUTRAL",candidate["direction"]}: return "SIGNAL_DIRECTION_MISMATCH",passed,None
        if s["signal_id"].startswith("macro_") and any(not by_feed[d]["mandatory"] for d in s["source_dependencies"]): return "MANDATORY_FEED_MISSING",passed,None
        if s["signal_id"]=="confirmed_bos_or_choch" and s["algorithm"]["parameters"].get("event")=="choch" and not any(x["signal_id"]=="displacement" and x["value"] is True for x in signals): return "INVALID_SIGNAL_SEMANTICS",passed,None
    passed.extend(["DEPENDENT_BARS_CLOSED","SIGNAL_DEPENDENCIES_KNOWN"])

    observed=[_dt(s[k]) for s in sources for k in ("observed_at","received_at")]
    observed += [_dt(s[k]) for s in signals for k in ("observed_at","effective_at")]
    observed.append(_dt(snapshot["quote"]["observed_at"]))
    observed.append(_dt(snapshot["market_state"]["schedule_checked_at"]))
    for e in snapshot["calendar"]["events"]:
        observed.append(_dt(e["received_at"]))
        observed += [_dt(e[k]) for k in ("released_at","revised_at","cancelled_at") if k in e]
    if as_of>now or any(x>as_of for x in observed): return "LOOKAHEAD_DATA",passed,None
    passed.append("CAUSALITY_VALID")
    market=snapshot["market_state"]
    if market["schedule_source_feed"] not in by_feed or (now-_dt(market["schedule_checked_at"])).total_seconds()>market["ttl_seconds"] or not market["tradable"] or market["session_state"]!="open": return "MARKET_CLOSED",passed,None
    passed.append("MARKET_OPEN")

    registry=[x["cluster_id"] for x in snapshot["correlation_clusters"]["clusters"]]
    if len(registry)!=len(set(registry)): return "UNKNOWN_CORRELATION_CLUSTER",passed,None
    portfolio=snapshot["portfolio"]
    refs=[c for p in portfolio["positions"] for c in p["correlation_clusters"]] + ([] if not candidate else candidate["correlation_clusters"])
    if any(c not in registry for c in refs): return "UNKNOWN_CORRELATION_CLUSTER",passed,None
    risk=_config("risk.yaml"); limits=risk["limits_percent"]
    if portfolio["daily_loss_percent"]>=limits["daily_loss"] or portfolio["weekly_loss_percent"]>=limits["weekly_loss"]: return "LOSS_LIMIT_REACHED",passed,None
    passed.append("LOSS_LIMITS_CLEAR")
    if portfolio["consecutive_losses"]>=risk["max_consecutive_losses"]: return "CONSECUTIVE_LOSS_LIMIT_REACHED",passed,None
    passed.append("CONSECUTIVE_LOSS_LIMIT_CLEAR")
    if candidate is None: return None,passed,None
    quote=snapshot["quote"]
    if quote["source_feed"] not in by_feed or quote["ask"]<quote["bid"]: return "INVALID_QUOTE",passed,None
    if (now-_dt(quote["observed_at"])).total_seconds()>quote["ttl_seconds"]: return "STALE_QUOTE",passed,None
    c=candidate; entry,stop,target=c["entry"],c["stop_loss"],c["target"]
    if not ((c["direction"]=="BUY" and target>entry>stop) or (c["direction"]=="SELL" and target<entry<stop)): return "INVALID_ORDER_FIELDS",passed,None
    if abs(c["tick_value"]-meta["tick_value"])>1e-9 or abs(round(c["quantity"]/meta["quantity_step"])-c["quantity"]/meta["quantity_step"])>1e-6 or abs(c["equity_at_sizing"]-portfolio["equity"])>1e-6: return "SIZING_MISMATCH",passed,None
    derived=abs(entry-stop)/tick*c["tick_value"]*c["quantity"]/c["equity_at_sizing"]*100
    if not isfinite(derived) or abs(derived*c["risk_multiplier"]-c["risk_percent"])>max(1e-6,c["risk_percent"]*.001): return "SIZING_MISMATCH",passed,None
    if not any(s["signal_id"]=="stop_outside_noise" and s["value"] is True for s in signals): return "STOP_INSIDE_NOISE",passed,None
    position_risk=sum(p["risk_percent"] for p in portfolio["positions"]); current=max(portfolio["open_risk_percent"],position_risk)
    if c["risk_percent"]>limits["per_trade"] or current+c["risk_percent"]>limits["portfolio_open_risk"] or max(portfolio["open_positions"],len(portfolio["positions"]))+1>risk["max_open_positions"]: return "PORTFOLIO_LIMIT_EXCEEDED",passed,None
    passed.append("PORTFOLIO_LIMITS_CLEAR")
    for cluster in c["correlation_clusters"]:
        cluster_risk=sum(p["risk_percent"] for p in portfolio["positions"] if cluster in p["correlation_clusters"])
        if cluster_risk+c["risk_percent"]>limits["correlated_cluster_risk"]: return "CORRELATED_LIMIT_EXCEEDED",passed,None
    passed.append("CORRELATED_LIMITS_CLEAR")
    costs=sum(v for k,v in c["estimated_costs"].items() if k!="unit")
    gross_risk=abs(entry-stop); reward=abs(target-entry); denominator=gross_risk+costs
    gross_rr=reward/gross_risk; net_rr=(reward-costs)/denominator
    if not all(isfinite(x) for x in (gross_rr,net_rr,denominator)) or denominator<=0 or net_rr<risk["net_rr"]["minimum"]: return "NET_RR_BELOW_MINIMUM",passed,None
    passed.append("NET_RR_ACCEPTABLE")
    return None,passed,(gross_rr,net_rr)


def _safe_gate(snapshot: Any):
    if not isinstance(snapshot, dict): return "INPUT_SCHEMA_INVALID",[],None
    try: return _gate(snapshot)
    except Exception: return "INTERNAL_ERROR",[],None


def evaluate(snapshot: Any) -> Dict[str,Any]:
    veto,passed,rr=_safe_gate(snapshot)
    if veto:
        out=_no_trade(snapshot,veto,passed,trust_identity=veto not in {"INPUT_SCHEMA_INVALID","INTERNAL_ERROR"})
        if validate_output(out):
            return _no_trade({},"INTERNAL_ERROR",[],trust_identity=False)
        return out
    try:
        asserted=[s for s in snapshot["signals"] if s["value"] is True]
        score=score_signals(asserted); band=quality_band(score); candidate=snapshot.get("candidate_trade")
        if band=="reject": out=_no_trade(snapshot,"SCORE_BELOW_MINIMUM",passed+["SCORING_COMPLETE"],score)
        elif band=="watch" or candidate is None:
            out=_base(snapshot,True); out.update(decision="WAIT",setup_quality_score=score,quality_band=band,rules_passed=passed+["SCORING_COMPLETE"],rules_failed=[],vetoes=[],warnings=["NO_EXECUTABLE_SETUP"] if candidate is None else [],explanation="Valid data, but no executable trade is approved.")
        else:
            gross,net=rr; out=_base(snapshot,True); out.update(decision=candidate["direction"],setup_quality_score=score,quality_band=band,risk_percent=candidate["risk_percent"],entry=candidate["entry"],stop_loss=candidate["stop_loss"],targets=[candidate["target"]],costs=dict(candidate["estimated_costs"]),gross_rr=gross,net_rr=net,rules_passed=passed+["SCORING_COMPLETE","TRADE_APPROVED"],rules_failed=[],vetoes=[],warnings=[],explanation="All mandatory gates passed and the setup is tradable.")
        if validate_output(out): raise ValueError("invalid output")
        return out
    except Exception:
        return _no_trade({},"INTERNAL_ERROR",[],trust_identity=False)


def evaluate_contract(snapshot: Dict[str,Any]) -> Dict[str,Optional[str]]:
    veto,_,_=_safe_gate(snapshot)
    return {"decision":"NO_TRADE" if veto else None,"veto":veto}


class DecisionEngine:
    def evaluate(self,snapshot: Dict[str,Any])->Dict[str,Any]: return evaluate(snapshot)
