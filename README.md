# Tracing Production Failures Across Distributed Logs and Request IDs (Truy vết lỗi Production qua Log phân tán và Request ID)

> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-production-log-correlation` | **License:** MIT

- **EN:** Reconstructs end-to-end failure paths across microservices, queues, and databases by correlating structured JSON logs, `request_id`/`trace_id`, and timestamps.
- **VI:** **Truy vết lỗi Production qua Log phân tán và Request ID** - Tái dựng luồng lỗi đầu-cuối qua microservice, hàng đợi và database bằng cách đối chiếu log JSON có cấu trúc, request_id/trace_id và dấu thời gian.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Tracing Production Failures Across Distributed Logs and Request IDs** (**Truy vết lỗi Production qua Log phân tán và Request ID**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- A production error spans an API gateway, backend services, background workers, and database queries.
- Debugging intermittent 500s or slow requests where a single service's logs only show part of the story.
- Auditing or improving structured logging and correlation-ID propagation across async boundaries.

**Sample Prompts (EN / VI):**
- *"Use `tst-production-log-correlation` to execute Tracing Production Failures Across Distributed Logs and Request IDs for my current project."*
- *"Áp dụng skill `tst-production-log-correlation` (Truy vết lỗi Production qua Log phân tán và Request ID) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Tracing Production Failures Across Distributed Logs and Request IDs."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never grep blindly across unindexed text without anchoring on a `request_id`, `trace_id`, `job_id`, or narrow UTC time window.
- Normalize all log timestamps to UTC and trace the request chronologically from ingress to failure.
- Verify that correlation IDs propagate across HTTP headers (`traceparent`, `x-request-id`) AND background job payloads.
- Redact or avoid logging PII, auth tokens, and secrets when inspecting or adding diagnostic logs.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Anchor Identifier** | `trace_id`, `request_id`, `order_id`, `job_id`, or exact UTC timestamp window. |
| **Service Topology** | Ingress gateway, downstream services, queues, and DB involved in the flow. |
| **Log/Trace Store** | Query interface (Grafana Loki, Datadog, CloudWatch, OpenTelemetry/Jaeger, or log files). |
| **Symptom** | HTTP status, timeout, or data mismatch reported. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Anchor Identifier": "<`trace_id`, `request_id`, `order_id`, `job_id`, >",
  "Service Topology": "<Ingress gateway, downstream services, queues, an>",
  "Log/Trace Store": "<Query interface (Grafana Loki, Datadog, CloudWat>",
  "Symptom": "<HTTP status, timeout, or data mismatch reported.>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Anchor on a Single Failing Trace or Request ID
  - Locate one concrete failing request in ingress/gateway logs and extract its `trace_id` or `x-request-id`.
  - Record the exact UTC timestamp and status code.

### Step 2: Correlate Across Downstream Services and Queues
  - Query all participating services and worker queues using the extracted correlation ID.
  - If a downstream hop drops the ID, correlate using `(user_id/entity_id + narrow +-2s UTC window)` and flag the propagation gap.

### Step 3: Build the Chronological Hop-by-Hop Timeline
  - Order all log lines and spans by UTC timestamp and compute per-hop latency.
  - Pinpoint the exact hop where latency spiked, an exception was thrown, or a retry loop started.

### Step 4: Compare Against a Healthy Request Trace
  - Pull a successful trace for the same endpoint and diff the sequence of hops, headers, and DB queries.
  - Identify missing context, unexpected null fields, or divergent branching.

### Step 5: Close Any Observability Gaps Found
  - Document the root hop and fix any missing `trace_id` propagation across HTTP clients or queue producers.
  - Ensure error logs include structured error codes and entity IDs without PII.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- UTC-First Rule: Always normalize multi-region or local-timezone logs to UTC before ordering events.
- End-to-End Propagation: Every async queue message must carry `trace_id`/`request_id` in message metadata.
- Zero-PII Logging: Never log passwords, session tokens, full credit card numbers, or raw auth headers.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Confusing logs from two different concurrent requests because `request_id` was not filtered.
- [!] Misreading timezone offsets (local browser time vs UTC server logs) and searching the wrong hour.
- [!] Swallowing original stack traces or root error causes when wrapping errors at service boundaries.

### Verification Checklist
- [ ] Correlated chronological hop-by-hop timeline for the failing request.
- [ ] Identified failing service/query and comparison with a healthy trace.
- [ ] List of any correlation-ID propagation or structured-logging gaps.
- [ ] Verified zero PII/secret exposure in newly added log fields.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/tst-production-log-correlation.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\tst-production-log-correlation` (Windows) or `~/.gemini/config/plugins/tst-production-log-correlation` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/tst-production-log-correlation/` into `.agents/skills/tst-production-log-correlation` or `.claude/skills/tst-production-log-correlation`.

### Repository Layout / Cấu trúc tệp
```text
tst-production-log-correlation/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/tst-production-log-correlation/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
