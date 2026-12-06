# Data as a Service in Fabric: alerts for customers and operators

The gold layer is not only for reports. The same tables can drive a service that warns people when something needs action. This section turns the health regulation lakehouse into that service.

## What gets alerted

| Rule | Trigger | Audience | Severity |
|---|---|---|---|
| REG_EXPIRY | Active registration expires within 30 days | Customer (the practitioner) and operator | High if 7 days or less, else Medium |
| NOTIF_THRESHOLD | 3 or more notifications for one practitioner in 90 days | Operator | High |
| CRITICAL_OPEN | Critical notification still Open or Under Assessment | Operator | Critical |
| LONG_INVESTIGATION | Investigation open more than 180 days | Operator | Medium |

Thresholds are notebook parameters, so the pipeline (or a person) can change them without editing code. The rules themselves are written to `gold_alert_rules` on every run, so the report can show what the service checks.

## How it flows

```
nb_03_gold_model ──► nb_04_gold_alerts ──► gold_alerts
                                      └──► gold_alert_outbox ──► Lookup (send = true)
                                                                 └► ForEach ► Office 365 Outlook (email)
```

1. **nb_04_gold_alerts** evaluates each rule against the gold facts and writes one row per alert to `gold_alerts`. `alert_id` is a hash of rule, entity and as-of date, so the same alert on the same day never duplicates.
2. It then builds `gold_alert_outbox`: one operator digest (first 10 alerts per rule) and one email per customer with an expiring registration. Each row holds recipient, subject, HTML body and a status of `pending` or `suppressed_demo`.
3. The pipeline reads pending rows with a Lookup and sends each through the Office 365 Outlook activity.

## Why an outbox table and not direct email from the notebook

- **Auditable:** every message that would be sent is a row you can query, report on and replay.
- **Governed:** sending stays in the pipeline, under the workspace's connections and permissions, not in code with secrets.
- **Testable:** you can run the rules and inspect the outbox without sending anything.

## Demo routing (synthetic data, real inboxes)

The data is synthetic, so no real practitioner gets email.

- Recipient addresses are pipeline base parameters (`operator_email`, `customer_email`). They are not in the notebook or this repo.
- The operator digest goes to the operator address.
- Only the first 3 customers (by PractitionerID) are routed to the customer inbox, using plus-addressing (`name+p0000123@domain`) so each looks like its own recipient. All others get `<id>@example.com` and status `suppressed_demo`.
- `as_of` is the latest NotificationDate in the data, so the synthetic timeline behaves like "today".

## Options considered

| Option | Verdict |
|---|---|
| Fabric Activator (Reflex) email | Good for real-time triggers on streams, but it only emails people inside the tenant. Not usable for external customers. |
| Office 365 Outlook pipeline activity | Chosen. Sends from a signed-in mailbox to any address. Needs a one-time sign-in to the connection. |
| Notebook calling an email API (SMTP, SendGrid) | Works, but puts secrets in code and bypasses Fabric governance. Avoided. |
| Power Automate from a Power BI alert | Fine for one KPI threshold, weak for per-customer messages. |

## Run it

1. Run `pl_health_regulation_daily` (scheduled daily at 6 AM Sydney time).
2. Check `gold_alerts` and `gold_alert_outbox` in the lakehouse.
3. After the Outlook connection is signed in, pending rows are emailed and the run log shows each send.
