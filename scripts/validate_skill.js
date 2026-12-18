#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
