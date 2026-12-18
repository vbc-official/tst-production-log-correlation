---
name: tst-production-log-correlation
description: >-
  Use when: A production error spans an API gateway, backend services, background workers, and database queries. Reconstructs end-to-end failure paths across microservices, queues, and databases by correlating structured JSON logs, `request_id`/`trace_id`, and timestamps. Produces: Correlated chronological hop-by-hop timeline for the failing request. | Kích hoạt khi cần: Truy vết lỗi Production qua Log phân tán và Request ID - Tái dựng luồng lỗi đầu-cuối qua microservice, hàng đợi và database bằng cách đối chiếu log JSON có cấu trúc, request_id/trace_id và dấu thời gian..
---

# Tracing Production Failures Across Distributed Logs and Request IDs (Truy vết lỗi Production qua Log phân tán và Request ID)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-production-log-correlation`
> **VI Summary:** Tái dựng luồng lỗi đầu-cuối qua microservice, hàng đợi và database bằng cách đối chiếu log JSON có cấu trúc, request_id/trace_id và dấu thời gian.

## 1. When to Use / Khi nào kích hoạt
- A production error spans an API gateway, backend services, background workers, and database queries.
- Debugging intermittent 500s or slow requests where a single service's logs only show part of the story.
- Auditing or improving structured logging and correlation-ID propagation across async boundaries.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Never grep blindly across unindexed text without anchoring on a `request_id`, `trace_id`, `job_id`, or narrow UTC time window.
- Normalize all log timestamps to UTC and trace the request chronologically from ingress to failure.
- Verify that correlation IDs propagate across HTTP headers (`traceparent`, `x-request-id`) AND background job payloads.
- Redact or avoid logging PII, auth tokens, and secrets when inspecting or adding diagnostic logs.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Anchor Identifier** | `trace_id`, `request_id`, `order_id`, `job_id`, or exact UTC timestamp window. |
| **Service Topology** | Ingress gateway, downstream services, queues, and DB involved in the flow. |
| **Log/Trace Store** | Query interface (Grafana Loki, Datadog, CloudWatch, OpenTelemetry/Jaeger, or log files). |
| **Symptom** | HTTP status, timeout, or data mismatch reported. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- UTC-First Rule: Always normalize multi-region or local-timezone logs to UTC before ordering events.
- End-to-End Propagation: Every async queue message must carry `trace_id`/`request_id` in message metadata.
- Zero-PII Logging: Never log passwords, session tokens, full credit card numbers, or raw auth headers.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Confusing logs from two different concurrent requests because `request_id` was not filtered.
- [!] Misreading timezone offsets (local browser time vs UTC server logs) and searching the wrong hour.
- [!] Swallowing original stack traces or root error causes when wrapping errors at service boundaries.

### Verification Checklist
- [ ] Correlated chronological hop-by-hop timeline for the failing request.
- [ ] Identified failing service/query and comparison with a healthy trace.
- [ ] List of any correlation-ID propagation or structured-logging gaps.
- [ ] Verified zero PII/secret exposure in newly added log fields.
