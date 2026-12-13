"""Bounded replay-only shift brief, composed from existing pure brain engines."""

from __future__ import annotations

import hashlib
import json
from html import escape

from iaiops.core.brain.alarm_flood import alarm_flood_report
from iaiops.core.brain.control_loop import control_loop_health
from iaiops.core.brain.dataquality import data_quality_scorecard
from iaiops.core.brain.diagnostics import alarm_bad_actors
from iaiops.core.brain.drift import slow_drift
from iaiops.core.evaluation.pdm import number, text
from iaiops.core.readiness.diagnostic import timestamp


def _rows(rows, start, end, gap, fields):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise ValueError("Supply 1..1000 source rows per series")
    previous = None
    complete = True
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Rows must be objects")
        ts = timestamp(row.get("ts"))
        if not start <= ts <= end or (previous is not None and ts <= previous):
            raise ValueError("Source clock outside window or not strictly increasing")
        if previous is not None and (ts - previous).total_seconds() > gap:
            complete = False
        previous = ts
        if row.get("quality") != "good" or row.get("blind", False):
            complete = False
        if not all(number(row.get(k)) and abs(row[k]) <= 1e100 for k in fields):
            complete = False
    if (timestamp(rows[0]["ts"]) - start).total_seconds() > gap:
        complete = False
    if (end - timestamp(rows[-1]["ts"])).total_seconds() > gap:
        complete = False
    return complete


def assess(data: dict) -> dict:
    """No current-clock fallback, inferred point mapping or LLM-dependent bytes."""
    if not isinstance(data, dict) or data.get("schema") != "iaiops.shift-input/v1":
        raise ValueError("Expected iaiops.shift-input/v1")
    if not text(data.get("declared_by")):
        raise ValueError("An operator must declare the supplied mapping and scope")
    if "context" in data and not text(data["context"]):
        raise ValueError("Context must be a bounded explicit scope note")
    window = data.get("window")
    if not isinstance(window, dict):
        raise ValueError("Declare a window")
    start, end = (timestamp(window.get(k)) for k in ("start", "end"))
    if not 0 < (end - start).total_seconds() <= 172800:
        raise ValueError("Window must be positive and at most 48 hours")
    gap = data.get("max_gap_s")
    if not number(gap) or not 0 < gap <= 3600:
        raise ValueError("Declare max_gap_s in (0,3600]")
    selected = {
        k: data[k]
        for k in (
            "schema",
            "context",
            "declared_by",
            "window",
            "max_gap_s",
            "drift",
            "loops",
            "alarms",
        )
        if k in data
    }
    encoded = json.dumps(selected, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    sections = []

    def card(name, result=None, evidence=None, reason=None, declaration=None):
        incomplete = result is None or result.get("status") == "insufficient_data"
        sections.append(
            {
                "name": name,
                "status": "insufficient_data" if incomplete else "assessed",
                "reliability": "missing_or_incomplete"
                if incomplete
                else "declared_replay_evidence",
                "confirmation": "待人确认",
                "reason": reason,
                "declaration": declaration,
                "result": result,
                "evidence": evidence or [],
            }
        )

    drift = data.get("drift")
    if drift is None:
        card("慢漂移", reason="未提供冻结基线与测点声明")
        card("数据质量", reason="未提供测点源时间与质量")
    else:
        if not isinstance(drift, dict) or not all(
            text(drift.get(k)) for k in ("unit", "condition")
        ):
            raise ValueError("Drift requires declared unit and condition")
        payload = {k: v for k, v in drift.items() if k not in {"unit", "condition"}}
        if payload.get("max_gap_s") != gap:
            raise ValueError("Use the same declared gap for brief and drift")
        _rows(payload.get("samples"), start, end, gap, ("value",))
        try:
            result = slow_drift(**payload)
        except TypeError as exc:
            raise ValueError("Invalid drift contract") from exc
        if result["status"] == "insufficient_data":
            card(
                "慢漂移",
                result,
                payload["samples"],
                reason="漂移证据不足；检查冻结基线、连续样本与质量",
                declaration={k: drift[k] for k in ("unit", "condition", "tag")},
            )
        else:
            card(
                "慢漂移",
                result,
                payload["samples"],
                declaration={k: drift[k] for k in ("unit", "condition", "tag")},
            )
        samples = [
            {
                "timestamp": r["ts"],
                "value": r.get("value"),
                "quality": r.get("quality") if not r.get("blind", False) else "bad",
            }
            for r in payload["samples"]
        ]
        quality = data_quality_scorecard(
            [
                {
                    "endpoint": "declared-replay",
                    "tags": [
                        {
                            "ref": payload["tag"],
                            "samples": samples,
                            "expected_update_s": gap,
                            "staleness_s": gap,
                            "gap_threshold_s": gap,
                        }
                    ],
                }
            ],
            now=window["end"],
        )
        card("数据质量", quality, payload["samples"])
    loops = data.get("loops", [])
    if not isinstance(loops, list) or len(loops) > 8:
        raise ValueError("Supply at most eight loops")
    if not loops:
        card("回路", reason="未提供人工声明的 PV/SP/OP 映射；不从 TEP 变量猜测")
    ids = set()
    for loop in loops:
        if not isinstance(loop, dict) or not all(
            text(loop.get(k)) for k in ("id", "pv_ref", "sp_ref", "op_ref", "unit")
        ):
            raise ValueError("Declare loop identity, PV/SP/OP refs and unit")
        if loop["id"] in ids:
            raise ValueError("Duplicate loop identity")
        ids.add(loop["id"])
        rows = loop.get("samples")
        valid = _rows(rows, start, end, gap, ("pv", "sp", "op"))
        policy = loop.get("policy")
        if not isinstance(policy, dict) or set(policy) != {"offset_band", "op_min", "op_max"}:
            raise ValueError("Declare offset_band and OP range in actual signal units")
        if not all(number(v) and abs(v) <= 1e100 for v in policy.values()):
            raise ValueError("Loop policy must be finite numeric")
        if policy["offset_band"] <= 0 or policy["op_min"] >= policy["op_max"]:
            raise ValueError("Invalid loop policy range")
        if valid and len(rows) >= 8:
            card(
                "回路 " + loop["id"],
                control_loop_health(rows, **policy),
                rows,
                declaration={k: v for k, v in loop.items() if k != "samples"},
            )
        else:
            card("回路 " + loop["id"], reason="样本不足、质量异常或窗口覆盖不完整")
    alarms = data.get("alarms")
    if alarms is None:
        card("报警", reason="未提供报警日志；缺失不等于零报警")
    else:
        if not isinstance(alarms, dict) or alarms.get("complete") is not True:
            raise ValueError("Alarm log needs an explicit complete-window declaration")
        events = alarms.get("events")
        if not isinstance(events, list) or len(events) > 1000:
            raise ValueError("Supply at most 1000 alarm events")
        previous = None
        for e in events:
            if not isinstance(e, dict) or not text(e.get("source")):
                raise ValueError("Alarms require source identities")
            ts = timestamp(e.get("timestamp"))
            if not start <= ts <= end or (previous is not None and ts < previous):
                raise ValueError("Alarm timestamps must be ordered inside the declared window")
            if e.get("state") not in {"ACTIVE", "RTN", "ACK"}:
                raise ValueError("Declare ACTIVE/RTN/ACK event state")
            previous = ts
        result = {"events": len(events), "complete_window_declared": True}
        if len(events) >= 2 and timestamp(events[-1]["timestamp"]) == timestamp(
            events[0]["timestamp"]
        ):
            card(
                "报警",
                {"status": "insufficient_data", **result},
                events,
                reason="报警事件时间跨度为零，不能计算负荷率",
            )
            events = None
        if events:
            result.update(
                {
                    "flood": alarm_flood_report(events, now=window["end"]),
                    "bad_actors": alarm_bad_actors(
                        events, window_minutes=(end - start).total_seconds() / 60
                    ),
                }
            )
        if events is not None:
            card("报警", result, events)
    return {
        "schema": "iaiops.shift-brief/v1",
        "context": data.get(
            "context", "Scope note not supplied; source clock semantics unverified"
        ),
        "window": window,
        "declared_by": data["declared_by"],
        "input_sha256": hashlib.sha256(encoded).hexdigest(),
        "scope": "离线只读复盘；可靠度表示证据完备性，不是概率；无根因确认或调参指令",
        "sections": sections,
    }


def _curve(rows: list) -> str:
    valid = [
        (i, r["value"])
        for i, r in enumerate(rows)
        if number(r.get("value")) and r.get("quality") == "good" and not r.get("blind", False)
    ]
    if not valid:
        return ""
    low, high = min(v for _, v in valid), max(v for _, v in valid)
    step = max(1, (len(rows) + 255) // 256)
    # Isolated points preserve gaps/bad-quality barriers; do not draw a false connecting line.
    dots = "".join(
        f'<circle cx="{20 + 600 * i / max(1, len(rows) - 1):.2f}" '
        f'cy="{110 - 90 * (v - low) / (high - low or 1):.2f}" r="2"/>'
        for i, v in valid
        if i % step == 0 or i == len(rows) - 1
    )
    return (
        '<svg viewBox="0 0 640 140" role="img" aria-label="源样本点图">'
        + dots
        + "</svg><p>横轴：样本序号；纵轴：当前序列范围；展示抽样步长 "
        + str(step)
        + "。完整证据见下方。</p>"
    )


def render(data: dict) -> bytes:
    report = assess(data)
    cards = []
    for row in report["sections"]:
        evidence = row["evidence"]
        curve_rows = evidence
        if evidence and "pv" in evidence[0]:
            curve_rows = [{**r, "value": r.get("pv")} for r in evidence]
        if evidence and "timestamp" in evidence[0] and row["name"] == "报警":
            window_start = timestamp(report["window"]["start"])
            counts = {}
            for event in evidence:
                index = int((timestamp(event["timestamp"]) - window_start).total_seconds() // 600)
                counts[index] = counts.get(index, 0) + int(event.get("state") == "ACTIVE")
            bucket_count = (
                int((timestamp(report["window"]["end"]) - window_start).total_seconds() // 600) + 1
            )
            curve_rows = [
                {"value": counts.get(i, 0), "quality": "good"} for i in range(bucket_count)
            ]
        result = row["result"] or {}
        headline = {
            k: result[k]
            for k in (
                "status",
                "signal",
                "contiguous_samples",
                "excluded_samples",
                "fleet_score",
                "fleet_status",
                "evaluated_tags",
                "verdict",
                "meanOffset",
                "oscillationIndex",
                "opSaturationLowPct",
                "opSaturationHighPct",
                "events",
            )
            if k in result
        }
        headline.update(
            {
                "assessment_status": row["status"],
                "reliability": row["reliability"],
                "reason": row["reason"],
                "declaration": row["declaration"],
            }
        )
        summary = escape(json.dumps(headline, ensure_ascii=False, sort_keys=True, indent=2))
        body = escape(
            json.dumps(row, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        )
        cards.append(
            "<section><h2>"
            + escape(row["name"])
            + " · 待人确认</h2><pre>"
            + summary
            + "</pre>"
            + (
                "<p>报警图：每 10 分钟 ACTIVE 事件数，含声明窗口内的零事件桶。</p>"
                if row["name"] == "报警" and curve_rows
                else ""
            )
            + _curve(curve_rows)
            + "<details><summary>展开完整计算结果与源证据</summary>"
            + "<pre>"
            + body
            + "</pre></details></section>"
        )
    header = escape(
        json.dumps(
            {k: v for k, v in report.items() if k != "sections"},
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
    )
    html = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        '<meta http-equiv="Content-Security-Policy" content="default-src &#39;none&#39;; '
        'style-src &#39;unsafe-inline&#39;">'
        "<title>Industrial-AIOps 交班简报</title><style>"
        "body{font:16px sans-serif;max-width:1000px;margin:32px auto;padding:16px}"
        "section{border-top:1px solid #bbb;padding:16px 0}"
        "pre{white-space:pre-wrap;overflow-wrap:anywhere}"
        "svg{max-height:180px;width:100%;fill:#2670a9}</style>"
        "<h1>Industrial-AIOps 交班简报</h1><pre>" + header + "</pre>" + "".join(cards) + "</html>"
    )
    raw = html.encode()
    if len(raw) > 8_000_000:
        raise ValueError("Brief exceeds 8 MB")
    return raw
