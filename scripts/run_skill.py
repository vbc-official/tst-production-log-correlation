#!/usr/bin/env python3
"""Python runner and input validator for tst-production-log-correlation."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "123",
  "slug": "tst-production-log-correlation",
  "title": "Tracing Production Failures Across Distributed Logs and Request IDs",
  "description": "Reconstructs end-to-end failure paths across microservices, queues, and databases by correlating structured JSON logs, `request_id`/`trace_id`, and timestamps.",
  "category": "Testing, Debugging & Quality",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Anchor Identifier",
      "detail": "`trace_id`, `request_id`, `order_id`, `job_id`, or exact UTC timestamp window."
    },
    {
      "field": "Service Topology",
      "detail": "Ingress gateway, downstream services, queues, and DB involved in the flow."
    },
    {
      "field": "Log/Trace Store",
      "detail": "Query interface (Grafana Loki, Datadog, CloudWatch, OpenTelemetry/Jaeger, or log files)."
    },
    {
      "field": "Symptom",
      "detail": "HTTP status, timeout, or data mismatch reported."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Anchor on a Single Failing Trace or Request ID",
      "actions": [
        "Locate one concrete failing request in ingress/gateway logs and extract its `trace_id` or `x-request-id`.",
        "Record the exact UTC timestamp and status code."
      ]
    },
    {
      "stepTitle": "Correlate Across Downstream Services and Queues",
      "actions": [
        "Query all participating services and worker queues using the extracted correlation ID.",
        "If a downstream hop drops the ID, correlate using `(user_id/entity_id + narrow +-2s UTC window)` and flag the propagation gap."
      ]
    },
    {
      "stepTitle": "Build the Chronological Hop-by-Hop Timeline",
      "actions": [
        "Order all log lines and spans by UTC timestamp and compute per-hop latency.",
        "Pinpoint the exact hop where latency spiked, an exception was thrown, or a retry loop started."
      ]
    },
    {
      "stepTitle": "Compare Against a Healthy Request Trace",
      "actions": [
        "Pull a successful trace for the same endpoint and diff the sequence of hops, headers, and DB queries.",
        "Identify missing context, unexpected null fields, or divergent branching."
      ]
    },
    {
      "stepTitle": "Close Any Observability Gaps Found",
      "actions": [
        "Document the root hop and fix any missing `trace_id` propagation across HTTP clients or queue producers.",
        "Ensure error logs include structured error codes and entity IDs without PII."
      ]
    }
  ],
  "rules": [
    "UTC-First Rule: Always normalize multi-region or local-timezone logs to UTC before ordering events.",
    "End-to-End Propagation: Every async queue message must carry `trace_id`/`request_id` in message metadata.",
    "Zero-PII Logging: Never log passwords, session tokens, full credit card numbers, or raw auth headers."
  ],
  "pitfalls": [
    "Confusing logs from two different concurrent requests because `request_id` was not filtered.",
    "Misreading timezone offsets (local browser time vs UTC server logs) and searching the wrong hour.",
    "Swallowing original stack traces or root error causes when wrapping errors at service boundaries."
  ],
  "checklist": [
    "Correlated chronological hop-by-hop timeline for the failing request.",
    "Identified failing service/query and comparison with a healthy trace.",
    "List of any correlation-ID propagation or structured-logging gaps.",
    "Verified zero PII/secret exposure in newly added log fields."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
