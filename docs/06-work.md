# Work — masters, directives, calendars, alerts

The Work family was added in ISA-95.00.04 as the dispatch-layer complement to Operations. Where Operations is concerned with *analytics* — what we should do, what we can do, what we did — Work is concerned with *the shop floor right now*. The two layers reference each other but model different concerns and tend to be consumed by different tools.

Roughly:

```
Operations layer (planning + reporting)             Work layer (execution + dispatch)
───────────────────────────────────────             ───────────────────────────────────
OperationsDefinition  ←──── references ────►  WorkMaster
OperationsRequest     ←──── derives ──────►   WorkRequest
OperationsResponse    ←──── derives ──────►   WorkResponse
                                                JobOrder
                                                WorkDirective
                                                WorkCalendar
                                                WorkAlert
```

In a small MES, you may not need both layers; one or the other is often sufficient. Larger systems use both because they're populated by different teams (planning vs operations) and consumed by different UIs (scheduler vs operator workstation).

## WorkMaster

A reusable template for a unit of work. Effectively a thinner wrapper around an `OperationsDefinition` aimed at the dispatch side:

```python
WorkMaster(
    id="WM-MAKE-WIDGET",
    description=["Standard make-widget job template"],
    operations_type=OperationsType.Production,
    operations_definition_id="OP-MAKE-WIDGET",   # link back to the recipe
    work_definition_id="WD-PROD-101",            # optional dispatch-specific definition
    parameter=[
        # default values for variable parameters in this template
    ],
)
```

Use a WorkMaster when you need a stable identifier for "the kind of job operators see", separate from the analytical OperationsDefinition.

## WorkDirective

A specific job being dispatched to the shop floor. Contains one or more `JobOrder` records.

```python
WorkDirective(
    id="WD-2026-05-25-001",
    operations_type=OperationsType.Production,
    work_master_id="WM-MAKE-WIDGET",
    job_order=[
        JobOrder(
            id="JOB-001",
            work_master_id="WM-MAKE-WIDGET",
            start_time=datetime(2026, 5, 25, 8, 0),
            end_time=datetime(2026, 5, 25, 16, 0),
            priority=1,
            request_state=RequestState.Dispatched,
            parameter=[
                Property(id="BatchSize", value=Quantity(quantity_string=50, unit_of_measure="each")),
            ],
        ),
    ],
)
```

A WorkDirective is what shows up on an operator's tablet: "JOB-001 is your next task, target 50 widgets, here are the parameters."

## WorkSchedule and WorkPerformance

Same shape as their Operations counterparts but oriented toward dispatch.

```python
WorkSchedule(
    id="WS-2026-W22",
    operations_type=OperationsType.Production,
    schedule_state=ScheduleState.Released,
    work_request=[
        WorkRequest(
            id="WR-001",
            work_master_id="WM-MAKE-WIDGET",
            start_time=datetime(2026, 5, 25, 8, 0),
            end_time=datetime(2026, 5, 25, 16, 0),
            priority=1,
            request_state=RequestState.Scheduled,
            quantity=Quantity(quantity_string=50, unit_of_measure="each"),
        ),
    ],
)

WorkPerformance(
    id="WP-2026-W22",
    work_response=[
        WorkResponse(
            id="WResp-001",
            work_request_id="WR-001",
            response_state=ResponseState.Completed,
            quantity=Quantity(quantity_string=49, unit_of_measure="each"),
        ),
    ],
)
```

The duplication with the Operations family is intentional. In a small MES you can use just OperationsSchedule/OperationsPerformance and ignore WorkSchedule/WorkPerformance. In a larger one, work-layer records are often what the operator-facing system stores (because they're cheaper to write at dispatch time) and operations-layer records are aggregated periodically for management reporting.

## WorkCapability

Currently-dispatchable capacity, parallel to OperationsCapability but expressed as work the floor *can take on right now*:

```python
WorkCapability(
    id="WCAP-2026-W22-LINE-A",
    operations_type=OperationsType.Production,
    start_time=datetime(2026, 5, 25, 0, 0),
    end_time=datetime(2026, 5, 31, 23, 59),
    capability_type="Available",
    capacity=Quantity(quantity_string=400, unit_of_measure="h"),
)
```

## WorkCalendar

Shift / availability calendars. Two layers:

- **WorkCalendarDefinition** — a reusable template ("24/7 three shifts", "Office hours M-F").
- **WorkCalendar** — a concrete instance applied to a specific equipment, person, or site.

```python
WorkCalendarDefinition(
    id="CAL-24-7-THREE-SHIFT",
    entry=[
        WorkCalendarEntry(
            id="MORNING-SHIFT",
            start_time=datetime(2026, 1, 1, 6, 0),
            end_time=datetime(2026, 1, 1, 14, 0),
            entry_type="Shift",
            capacity_factor=1.0,
        ),
        # afternoon, night, etc.
    ],
)

WorkCalendar(
    id="CAL-LINE-A-2026-W22",
    work_calendar_definition_id="CAL-24-7-THREE-SHIFT",
    start_time=datetime(2026, 5, 25, 0, 0),
    end_time=datetime(2026, 5, 31, 23, 59),
    entry=[
        # any line-specific overrides for this week
    ],
)
```

`entry_type` is a free string by convention — common values are `"Shift"`, `"Outage"`, `"Holiday"`, `"Maintenance"`. `capacity_factor` is a 0–1 multiplier on baseline capacity, useful for "half-shift" or "training day" entries.

## WorkAlert

Notifications raised during execution. Two layers again:

- **WorkAlertDefinition** — the rule describing when an alert fires.
- **WorkAlert** — a specific firing.

```python
WorkAlertDefinition(
    id="ALERT-DEF-TEMP-EXCURSION",
    description=["Reactor temperature exceeds upper limit"],
    severity="High",
    condition="Reactor.Temperature > 95°C for > 60s",
)

WorkAlert(
    id="ALERT-2026-05-25-001",
    work_alert_definition_id="ALERT-DEF-TEMP-EXCURSION",
    severity="High",
    raised_at=datetime(2026, 5, 25, 10, 47),
    message="Reactor R-101 at 97.2°C during JOB-001",
)
```

The `condition` field is intentionally free-form — ISA-95 doesn't standardise an alert rule language, and vendor-specific syntaxes are common (SQL, OPC-UA EventFilter, EPL, etc.).

## When to pick Work vs Operations

Rule of thumb:

- **Working with planners, schedulers, capacity analysis, performance reporting?** Use the Operations classes.
- **Building an operator-facing app, dispatching jobs, alerting on excursions?** Use the Work classes.
- **Both?** Use both. They reference each other through IDs.
- **Building something small?** Pick one and add the other later.
