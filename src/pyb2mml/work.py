"""ISA-95 Work model (the job-control extension to Operations).

The Work family (introduced in ISA-95.00.04 §11–13) models the dispatching
side of MOM. Where Operations describes *what* to do and *what happened*,
Work describes the *job order* that ties a specific instance of execution
to people and equipment on the floor.

    WorkMaster        — template for a unit of work (per product/route).
    WorkDirective     — a specific job to execute, derived from a master.
    WorkSchedule      — multiple work directives organised in time.
    WorkPerformance   — execution record of a work schedule.
    WorkCapability    — currently-dispatchable work capacity.
    WorkCalendar      — shift / availability calendar.
    WorkAlert         — notification raised during execution.

The pairing with Operations is intentional: every Operations* object has
a Work* counterpart that captures the *dispatch* layer. In practice, MES
systems lean on Work for the shop-floor app and Operations for the
schedule-vs-actual reporting.
"""

from __future__ import annotations

from datetime import datetime

from pyb2mml.enums import OperationsType, RequestState, ResponseState, ScheduleState
from pyb2mml.identity import ISA95Entity, Identifiable, Property
from pyb2mml.primitives import Quantity


# ==========================================================================
# WorkMaster — work template
# ==========================================================================


class WorkMaster(ISA95Entity):
    """Template for a unit of work (ISA-95.00.04 §11.2).

    A WorkMaster is to a WorkDirective what an OperationsDefinition is to
    an OperationsRequest — the recipe / route definition.
    """

    operations_type: OperationsType | None = None
    operations_definition_id: str | None = None
    work_definition_id: str | None = None
    parameter: list[Property] = []


# ==========================================================================
# WorkDirective — specific job
# ==========================================================================


class JobOrder(Identifiable):
    """A specific dispatchable job."""

    work_master_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    priority: int | None = None
    request_state: RequestState | None = None
    parameter: list[Property] = []


class WorkDirective(ISA95Entity):
    """A directive issued to the shop floor (ISA-95.00.04 §11.3)."""

    operations_type: OperationsType | None = None
    work_master_id: str | None = None
    job_order: list[JobOrder] = []


# ==========================================================================
# WorkSchedule
# ==========================================================================


class WorkRequest(Identifiable):
    work_master_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    priority: int | None = None
    request_state: RequestState | None = None
    quantity: Quantity | None = None
    parameter: list[Property] = []


class WorkSchedule(ISA95Entity):
    """Planned work (ISA-95.00.04 §12)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    schedule_state: ScheduleState | None = None
    work_request: list[WorkRequest] = []


# ==========================================================================
# WorkPerformance
# ==========================================================================


class WorkResponse(Identifiable):
    work_request_id: str | None = None
    work_directive_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    response_state: ResponseState | None = None
    quantity: Quantity | None = None
    parameter: list[Property] = []


class WorkPerformance(ISA95Entity):
    """Recorded execution of a :class:`WorkSchedule` (ISA-95.00.04 §13)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    work_response: list[WorkResponse] = []


# ==========================================================================
# WorkCapability
# ==========================================================================


class WorkCapability(ISA95Entity):
    """Currently-dispatchable work capacity (ISA-95.00.04 §11.4)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    capability_type: str | None = None
    capacity: Quantity | None = None


# ==========================================================================
# WorkCalendar — shift / availability
# ==========================================================================


class WorkCalendarEntry(Identifiable):
    start_time: datetime | None = None
    end_time: datetime | None = None
    entry_type: str | None = None
    """Conventional values: 'Shift', 'Outage', 'Holiday', 'Maintenance'."""

    capacity_factor: float | None = None
    """0.0–1.0 multiplier on baseline capacity (e.g. 0.5 for half-shift)."""


class WorkCalendarDefinition(Identifiable):
    """Reusable calendar template (e.g. '24/7 three shifts')."""

    entry: list[WorkCalendarEntry] = []


class WorkCalendar(ISA95Entity):
    """Concrete calendar applied to an equipment / personnel / site."""

    work_calendar_definition_id: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    entry: list[WorkCalendarEntry] = []


# ==========================================================================
# WorkAlert
# ==========================================================================


class WorkAlertDefinition(ISA95Entity):
    """Conditions under which a :class:`WorkAlert` is raised."""

    severity: str | None = None
    condition: str | None = None
    """Free-form rule description; vendor-specific syntax."""


class WorkAlert(ISA95Entity):
    """An alert raised during work execution."""

    work_alert_definition_id: str | None = None
    severity: str | None = None
    raised_at: datetime | None = None
    cleared_at: datetime | None = None
    message: str | None = None
