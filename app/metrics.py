from prometheus_client import Gauge, Counter

CONFUSION_RATIO = Gauge(
    "conceptpulse_confusion_percentage",
    "Live percentage of confused students on the active topic",
)

ALERTS_TRIGGERED = Counter(
    "conceptpulse_threshold_alerts_total",
    "Total times classroom confusion crossed the 25 percent threshold",
)