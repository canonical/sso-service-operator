# observability Specification

## Purpose

Operators need to see if SSO sign-ins work and if the service answers. This capability says what the charm gives to the observability stack:

- the logs of the workload, with one log alert
- a scrape job, with alert rules
- a dashboard
- the settings for traces

Key decisions:

- **The log alert selects on a label that the streams have**. The streams that Pebble forwards have the label `charm` and no label `juju_charm`. A rule with the topology labels of the library can select on `juju_charm`, and it then matches no stream. Thus the rule has its own selector, and the charm turns the topology labels off.
- **The log alert also groups by the UUID of the model**, because 2 models can have one name.
- **2 alert rules use the metrics of the service**. One rule is for sign-ins that end as unavailable. The other rule is for writes to the Tenant Service that fail.
- **Each unit accepts a tracing provider that sent only one endpoint**.

Non-goals:

- The content of the logs and the list of the metrics. They belong to the service.
- Alert rules for one tenant or for one SSO connection.

## Requirements
### Requirement: Logs
The charm SHALL send the logs of the workload to each provider of the `logging` relation (interface `loki_push_api`), through the log forwarding of Pebble. The relation is optional.

#### Scenario: Loki is related
- **WHEN** the operator adds the `logging` relation
- **THEN** Pebble forwards the logs of the workload to the provider

### Requirement: The log alert
The charm SHALL give the provider of the `logging` relation one alert rule, `HighFrequencyHighSeverityLog`, with the label `severity: error`. The rule counts log lines as the next requirement says. The rule fires when a group has more than 100 such lines in 5 minutes. The charm SHALL NOT let the library add topology labels to the rule.

#### Scenario: Many error lines
- **WHEN** one application writes 150 log lines with the level `error` in 5 minutes
- **THEN** the alert `HighFrequencyHighSeverityLog` fires for that application

#### Scenario: The rule in the relation data
- **WHEN** the `logging` relation exists
- **THEN** the expression of the rule in the relation data has the selector `{charm="sso-service"}`
- **AND** the only label of the rule is `severity`

### Requirement: The log lines that the alert counts
The rule of the log alert SHALL count log lines in this way:

- The rule selects the streams with the label `charm="sso-service"`.
- The rule reads each line as JSON and ignores a line that is not JSON.
- The rule counts a line whose `level` is `error`, `dpanic`, `panic` or `fatal`, in any letter case.
- The rule groups the count by `juju_model`, `juju_model_uuid`, `juju_application` and `level`.

#### Scenario: Lines that count and lines that do not
- **WHEN** the workload writes a JSON line with the `level` `ERROR`, a JSON line with the `level` `warn`, and a line that is not JSON
- **THEN** the rule counts only the line with the `level` `ERROR`

### Requirement: Metrics
The charm SHALL offer one scrape job over the `metrics-endpoint` relation (interface `prometheus_scrape`). The relation is optional. The name of the job is `sso_service_metrics`. The job reads the path `/api/v0/metrics` on port `8080` of every unit. Each alert rule of the next 2 requirements groups its result by `juju_model` and `juju_application`.

#### Scenario: Prometheus is related
- **WHEN** the operator adds the `metrics-endpoint` relation
- **THEN** Prometheus gets the job `sso_service_metrics`, which reads `/api/v0/metrics` on port `8080` of each unit

### Requirement: Alert rules for the units
The charm SHALL give the provider of the `metrics-endpoint` relation these alert rules for the units of the application:

| alert | fires when | severity |
|---|---|---|
| `SSOServiceUnavailable-multiple` | less than 70% of the units of the application are up, for 1 minute | `error` |
| `SSOServiceUnavailable-all` | no unit of the application is up, for 1 minute | `fatal` |

#### Scenario: All units are down
- **WHEN** Prometheus can scrape no unit of the application for 1 minute
- **THEN** the alert `SSOServiceUnavailable-all` fires with the severity `fatal`

### Requirement: Alert rules for sign-ins and writes
The charm SHALL give the provider of the `metrics-endpoint` relation these alert rules on the metrics of the service:

| alert | fires when | severity |
|---|---|---|
| `SSOSignInsUnavailable` | the rate of `sso_callback_outcomes_total` with the reason `unavailable` over 10 minutes is above 0.1 a second, for 10 minutes | `warning` |
| `SSOTenantServiceWritesFailing` | `sso_tenant_service_write_failures_total` goes up by more than 5 in 15 minutes | `warning` |

#### Scenario: Sign-ins end as unavailable
- **WHEN** SSO sign-ins end as `unavailable` at more than 0.1 a second for 10 minutes
- **THEN** the alert `SSOSignInsUnavailable` fires with the severity `warning`

### Requirement: The dashboard
The charm SHALL give one dashboard over the `grafana-dashboard` relation (interface `grafana_dashboard`). The relation is optional. The title of the dashboard is `SSO Service` and its uid is `sso-service`. The dashboard has the 6 panels of the next 2 requirements, each for the selected model and application.

#### Scenario: Grafana is related
- **WHEN** the operator adds the `grafana-dashboard` relation
- **THEN** Grafana gets the dashboard `SSO Service` with the 6 panels

### Requirement: The panels of SSO sign-ins
The dashboard SHALL have these panels about SSO sign-ins:

| panel | shows |
|---|---|
| `SSO sign-in callbacks by outcome` | the rate of `sso_callback_outcomes_total` for each `reason` |
| `First sign-ins let through to Kratos` | the rate of `sso_first_sign_ins_total` for each `outcome` |
| `Attempts verified and refused at login-ui` | the rates of `sso_attempts_verified_total` and `sso_verify_attempt_refused_total` |

#### Scenario: Sign-ins that end as unavailable
- **WHEN** SSO sign-ins end with the reason `unavailable`
- **THEN** the panel `SSO sign-in callbacks by outcome` shows a rate for the reason `unavailable`

### Requirement: The panels of the database, HTTP and the Tenant Service
The dashboard SHALL have these panels about the work of the service:

| panel | shows |
|---|---|
| `Database query time (p95)` | the 95th percentile of `storage_query_duration_seconds` for each `operation` |
| `HTTP response time (p95)` | the 95th percentile of `http_response_time_seconds` for each `route` |
| `tenant-service write failures` | the increase of `sso_tenant_service_write_failures_total` in 15 minutes for each `rpc` |

#### Scenario: Writes to the Tenant Service fail
- **WHEN** writes of the service to the Tenant Service fail
- **THEN** the panel `tenant-service write failures` shows the increase for each `rpc`

### Requirement: Tracing
The charm SHALL ask the provider of the `tracing` relation (interface `tracing`) for the protocols `otlp_http` and `otlp_grpc`. The relation is optional and takes one provider. The charm sets these variables:

| variable | with a provider that sent an endpoint | without one |
|---|---|---|
| `TRACING_ENABLED` | true | false |
| `OTEL_HTTP_ENDPOINT` | the `otlp_http` endpoint without its scheme | empty |
| `OTEL_GRPC_ENDPOINT` | the `otlp_grpc` endpoint without its scheme | empty |

#### Scenario: No tracing relation
- **WHEN** the operator does not add the `tracing` relation
- **THEN** the charm plans the service with `TRACING_ENABLED` false and both endpoints empty

### Requirement: A tracing provider that sent one endpoint
When the provider did not send one of the 2 endpoints, the charm SHALL leave the variable of that endpoint empty and set the other variable. This applies to each unit. The charm SHALL read the endpoints from the data of the provider only. The charm reconciles when an endpoint changes and when the provider removes it.

#### Scenario: The provider sends only the HTTP endpoint
- **WHEN** the provider is ready and sends `http://tempo:4318` for `otlp_http` and nothing for `otlp_grpc`
- **THEN** each unit plans the service with `TRACING_ENABLED` true and `OTEL_HTTP_ENDPOINT` set to `tempo:4318`
- **AND** `OTEL_GRPC_ENDPOINT` is empty
