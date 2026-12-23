"""Order and booking progress rules shared by the vendor inbox and customer tracking.

Stored values from the first release stay valid: `initiated` is shown as "Order placed"
and `packed` as "Ready for dispatch".
"""

from collections.abc import Sequence

STEPS = {
    "product": ("initiated", "confirmed", "preparing", "packed", "out_for_delivery", "delivered"),
    "service": ("requested", "accepted", "scheduled", "in_progress", "completed"),
}
CLOSED = {"cancelled", "declined"}
FINISHED = CLOSED | {"delivered", "completed"}
LABELS = {
    "initiated": "Order placed",
    "confirmed": "Vendor confirmed",
    "preparing": "Preparing",
    "packed": "Ready for dispatch",
    "out_for_delivery": "Out for delivery",
    "delivered": "Delivered",
    "requested": "Enquiry sent",
    "accepted": "Accepted by vendor",
    "scheduled": "Scheduled",
    "in_progress": "In progress",
    "completed": "Completed",
    "declined": "Declined by vendor",
    "cancelled": "Cancelled",
}


def label(status: str) -> str:
    return LABELS.get(status, status.replace("_", " ").capitalize())


def first_status(kind: str) -> str:
    return STEPS[kind][0]


def is_open_to_customer_cancellation(kind: str, status: str) -> bool:
    return status == first_status(kind)


def next_statuses(kind: str, status: str, history: Sequence[str]) -> list[str]:
    """Vendors may skip forward, step back once to correct a mistake, or close an open order.

    Closed orders are final, so a vendor cannot revive an order its customer cancelled.
    """
    if status in CLOSED:
        return []
    steps = STEPS[kind]
    position = steps.index(status) if status in steps else -1
    options = list(steps[position + 1 :])
    if status not in FINISHED:
        if kind == "service" and position <= 0:
            options.append("declined")
        options.append("cancelled")
    earlier = next(
        (s for s in reversed(history) if s in steps and steps.index(s) < position), None
    )
    if earlier:
        options.append(earlier)
    return options


def timeline(kind: str, status: str, events: Sequence) -> list[dict]:
    """Describe each lifecycle step with the time it was recorded, if it was."""
    steps = STEPS[kind]
    latest = {event.status: event for event in events}
    if status in steps:
        position = steps.index(status)
    else:
        reached = [steps.index(e.status) for e in events if e.status in steps]
        position = reached[-1] if reached else 0
    closed = status not in steps

    def entry(name: str, state: str) -> dict:
        event = latest.get(name) if state != "upcoming" else None
        return {
            "status": name,
            "label": label(name),
            "state": "skipped" if state == "done" and event is None else state,
            "reached_at": event.created_at if event else None,
        }

    path = steps[: position + 1] if closed else steps
    rows = [
        entry(
            name,
            "current"
            if index == position and not closed
            else "done"
            if index <= position
            else "upcoming",
        )
        for index, name in enumerate(path)
    ]
    if closed:
        rows.append(entry(status, "current"))
    return rows
