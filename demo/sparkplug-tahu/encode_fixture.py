"""Run in a separate process with the pinned Tahu python/core on PYTHONPATH."""

import base64
import json
import time

import sparkplug_b as tahu


def pack(payload):
    return base64.b64encode(payload.SerializeToString()).decode()


death = tahu.getNodeDeathPayload()
birth = tahu.getNodeBirthPayload()
timestamp_ms = int(time.time() * 1000)
tahu.addMetric(birth, "Power", 10, tahu.MetricDataType.Double, 42.0, timestamp_ms)
data = tahu.getDdataPayload()
tahu.addMetric(data, None, 10, tahu.MetricDataType.Double, 43.0, timestamp_ms)
tahu.getNodeDeathPayload()
rebirth = tahu.getNodeBirthPayload()
tahu.addMetric(rebirth, "Energy", 10, tahu.MetricDataType.Double, 44.0, timestamp_ms)
# Additional independently encoded device frames; still a synthetic publisher.
device = tahu.getDeviceBirthPayload()
for name, alias, kind, value in [
    ("Count", 1, tahu.MetricDataType.Int32, -7),
    ("Running", 2, tahu.MetricDataType.Boolean, True),
    ("Label", 3, tahu.MetricDataType.String, "pump-a"),
    ("Power", 4, tahu.MetricDataType.Double, 12.5),
]:
    tahu.addMetric(device, name, alias, kind, value, timestamp_ms)
device_data = tahu.getDdataPayload()
tahu.addMetric(device_data, None, 4, tahu.MetricDataType.Double, 13.5, timestamp_ms)
history = tahu.getDdataPayload()
tahu.addMetric(history, None, 4, tahu.MetricDataType.Double, 1.0, timestamp_ms - 10000)
history.metrics[-1].is_historical = True
device_death = tahu.getDdataPayload()  # DDEATH carries only timestamp/seq.
print(
    json.dumps(
        {
            "birth": pack(birth),
            "data": pack(data),
            "death": pack(death),
            "rebirth": pack(rebirth),
            "timestamp_ms": timestamp_ms,
            "device_birth": pack(device),
            "device_data": pack(device_data),
            "device_history": pack(history),
            "device_death": pack(device_death),
        }
    )
)
