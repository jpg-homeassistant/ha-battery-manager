"""Project battery telemetry into physical sets conservatively."""

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from math import isfinite

LOW_PERCENT = 20
CRITICAL_PERCENT = 5


class SourceKind(StrEnum):
    """Supported source measurements."""

    PERCENT = "percent"
    BINARY = "binary"


class BatteryStatus(StrEnum):
    """A measurement or battery set's current status."""

    NORMAL = "normal"
    LOW = "low"
    CRITICAL = "critical"
    UNKNOWN = "unknown"
    UNAVAILABLE = "unavailable"


class BatteryAvailability(StrEnum):
    """How much of a set's telemetry is currently known."""

    COMPLETE = "complete"
    PARTIAL = "partial"
    NO_DATA = "no_data"


@dataclass(frozen=True, slots=True)
class Source:
    """A registry-backed source. Its registry ID survives an entity rename."""

    registry_id: str
    entity_id: str
    device_id: str | None
    config_entry_id: str | None
    config_subentry_id: str | None
    kind: SourceKind


@dataclass(frozen=True, slots=True)
class Reading:
    """A current observation from one source."""

    source: Source
    status: BatteryStatus
    percent: float | None = None


@dataclass(frozen=True, slots=True)
class BatterySet:
    """Readings associated with one physical set on a device."""

    device_id: str
    assignment_id: str | None
    readings: tuple[Reading, ...]

    @property
    def availability(self) -> BatteryAvailability:
        """Describe completeness independently of the reported severity."""
        missing = {BatteryStatus.UNKNOWN, BatteryStatus.UNAVAILABLE}
        count = sum(reading.status not in missing for reading in self.readings)
        if count == 0:
            return BatteryAvailability.NO_DATA
        if count != len(self.readings):
            return BatteryAvailability.PARTIAL
        return BatteryAvailability.COMPLETE

    @property
    def status(self) -> BatteryStatus:
        """Report the most severe known status, preserving indeterminate states."""
        statuses = {reading.status for reading in self.readings}
        for status in (
            BatteryStatus.CRITICAL,
            BatteryStatus.LOW,
            BatteryStatus.NORMAL,
            BatteryStatus.UNKNOWN,
            BatteryStatus.UNAVAILABLE,
        ):
            if status in statuses:
                return status
        return BatteryStatus.UNKNOWN


@dataclass(frozen=True, slots=True)
class Inventory:
    """A projection of resolved sets and sources awaiting association."""

    sets: tuple[BatterySet, ...]
    unassigned: tuple[Reading, ...]


def read_source(source: Source, state: str | None, unit: str | None = None) -> Reading:
    """Convert native state semantics without estimating telemetry."""
    if state is None or state == "unavailable":
        return Reading(source, BatteryStatus.UNAVAILABLE)
    if source.kind is SourceKind.BINARY:
        if state == "on":
            return Reading(source, BatteryStatus.LOW)
        if state == "off":
            return Reading(source, BatteryStatus.NORMAL)
        return Reading(source, BatteryStatus.UNKNOWN)
    if unit != "%":
        return Reading(source, BatteryStatus.UNKNOWN)
    try:
        percent = float(state)
    except ValueError:
        return Reading(source, BatteryStatus.UNKNOWN)
    if not isfinite(percent) or not 0 <= percent <= 100:
        return Reading(source, BatteryStatus.UNKNOWN)
    if percent <= CRITICAL_PERCENT:
        status = BatteryStatus.CRITICAL
    elif percent <= LOW_PERCENT:
        status = BatteryStatus.LOW
    else:
        status = BatteryStatus.NORMAL
    return Reading(source, status, percent)


def _can_associate(readings: list[Reading]) -> bool:
    """Recognize a single source or one complementary pair from the same origin."""
    if len(readings) == 1:
        return True
    if len(readings) != 2:
        return False
    first, second = (reading.source for reading in readings)
    return (
        first.kind is not second.kind
        and first.config_entry_id is not None
        and first.config_entry_id == second.config_entry_id
        and first.config_subentry_id == second.config_subentry_id
    )


def group_readings(
    readings: Iterable[Reading], assignments: Mapping[str, str] | None = None
) -> Inventory:
    """Group sources by device and accept explicit stable set assignments."""
    grouped: dict[tuple[str, str | None], list[Reading]] = defaultdict(list)
    unassigned: list[Reading] = []
    for reading in sorted(readings, key=lambda item: item.source.registry_id):
        source = reading.source
        if source.device_id is None:
            unassigned.append(reading)
            continue
        assignment_id = assignments.get(source.registry_id) if assignments is not None else None
        if assignment_id == "":
            unassigned.append(reading)
            continue
        grouped[source.device_id, assignment_id].append(reading)

    sets: list[BatterySet] = []
    for (device_id, assignment_id), candidates in grouped.items():
        if assignment_id is None and not _can_associate(candidates):
            unassigned.extend(candidates)
            continue
        sets.append(BatterySet(device_id, assignment_id, tuple(candidates)))
    return Inventory(tuple(sets), tuple(unassigned))
