"""Connection management for OT endpoints (vendor-neutral, multi-protocol).

No protocol holds a long-lived persistent session here: a client is opened,
used, and closed per call. ``opcua_session`` / ``modbus_session`` / etc. are
assembled from :func:`iaiops.core.runtime.session_factory.make_session`, which
enforces the shared lifecycle for every protocol: they build the right
client from a :class:`TargetConfig`, connect, yield the live client, and always
tear down, translating client failures into a teaching ``OTConnectionError``.
Each protocol's build/translate helpers live in its connector package
(``iaiops.connectors.<proto>.transport``) and are re-exported here; the client
*factories* stay late-bound (``lambda``) against THIS module's globals so tests
keep monkeypatching ``connection._build_<proto>_*`` without a live PLC.

READ-FIRST: reads are non-destructive. The few write/command tools are gated by
the governance harness (high risk_tier, dry-run + double-confirm, undo capture).
"""

from __future__ import annotations

from typing import Any

from iaiops.connectors.bacnet import transport as _bacnet_tx
from iaiops.connectors.eip import transport as _eip_tx
from iaiops.connectors.ethercat import transport as _ethercat_tx
from iaiops.connectors.fins import transport as _fins_tx
from iaiops.connectors.iolink import transport as _iolink_tx
from iaiops.connectors.mc import transport as _mc_tx
from iaiops.connectors.modbus import transport as _modbus_tx
from iaiops.connectors.opcua import transport as _opcua_tx
from iaiops.connectors.profinet import transport as _profinet_tx
from iaiops.connectors.s7 import transport as _s7_tx
from iaiops.connectors.secsgem import transport as _secsgem_tx
from iaiops.connectors.sparkplug import transport as _mqtt_tx
from iaiops.core.runtime.config import AppConfig, TargetConfig, load_config
from iaiops.core.runtime.session_factory import (
    OTConnectionError,
    OTProtocolError,
    make_session,
)

__all__ = [
    "ConnectionManager",
    "OTConnectionError",
    "OTProtocolError",
    "bacnet_session",
    "eip_session",
    "ethercat_master",
    "fins_session",
    "make_session",
    "mc_session",
    "modbus_session",
    "mqtt_session",
    "mqtt_tap_session",
    "opcua_session",
    "profinet_dcp",
    "s7_session",
    "secsgem_session",
    "ethercat_master",
    "iolink_session",
    "make_session",
    "mc_session",
    "modbus_session",
    "mqtt_session",
    "mqtt_tap_session",
    "opcua_session",
    "profinet_dcp",
    "s7_session",
    "secsgem_session",
]

# Back-compat re-exports: the documented monkeypatch points for tests
# (``monkeypatch.setattr(connection, "_build_*", …)``) and still imported by
# a few modules (e.g. opcua diagnostics).
_build_opcua_client = _opcua_tx._build_opcua_client
_translate_opcua = _opcua_tx._translate_opcua
_is_modbus_rtu = _modbus_tx._is_modbus_rtu
_modbus_endpoint_str = _modbus_tx._modbus_endpoint_str
_build_modbus_client = _modbus_tx._build_modbus_client
_build_modbus_serial_client = _modbus_tx._build_modbus_serial_client
_translate_modbus = _modbus_tx._translate_modbus
_build_s7_client = _s7_tx._build_s7_client
_translate_s7 = _s7_tx._translate_s7
_build_mc_client = _mc_tx._build_mc_client
_translate_mc = _mc_tx._translate_mc
_build_fins_client = _fins_tx._build_fins_client
_translate_fins = _fins_tx._translate_fins
_build_mqtt_client = _mqtt_tx._build_mqtt_client
_translate_mqtt = _mqtt_tx._translate_mqtt
_build_eip_client = _eip_tx._build_eip_client
_translate_eip = _eip_tx._translate_eip
_build_ethercat_master = _ethercat_tx._build_ethercat_master
_translate_ethercat = _ethercat_tx._translate_ethercat
_build_secsgem_host = _secsgem_tx._build_secsgem_host
_translate_secsgem = _secsgem_tx._translate_secsgem
_build_profinet_dcp = _profinet_tx._build_profinet_dcp
_translate_profinet = _profinet_tx._translate_profinet
_build_bacnet_network = _bacnet_tx._build_bacnet_network
_translate_endpoint_error = _bacnet_tx._translate_endpoint_error
_build_iolink_client = _iolink_tx._build_iolink_client
_translate_iolink = _iolink_tx._translate_iolink

# Session assembly. The ``build=lambda ...`` indirection resolves the factory
# through THIS module's globals at call time, keeping the patch points working.

opcua_session = make_session(
    protocol="opcua",
    build=lambda target: _build_opcua_client(target),
    # NOT a plain client.connect(): asyncua's sync Client starts a non-daemon
    # ThreadLoop in its constructor, so a failed connect must tear it down again
    # (make_session skips close on connect failure) or the thread leaks forever.
    connect=_opcua_tx._connect_opcua,
    close=lambda client: client.disconnect(),
    translate=_translate_opcua,
)


def _prepare_modbus(client: Any, target: Any, **_kwargs: Any) -> None:
    """Carry the endpoint's unit id (and sensor profile) ON the client.

    A session-scoped read gets a live client and nothing else, and Modbus needs a
    unit id per request. Defaulting to 1 when it is missing would silently read a
    DIFFERENT device on any site that uses another unit — returning plausible
    values from the wrong place rather than an error. So the session attaches it
    at open time, and the reader takes it from there rather than assuming.
    """
    client.iaiops_unit_id = int(getattr(target, "unit_id", 1) or 1)
    # Same reason for the sensor profile: `ch:<name>` refs decode through it, and
    # a session-scoped read has no other way to reach the endpoint's config. The
    # TARGET is attached, not a copy of the profile: the reader resolves the
    # profile on every read, the same way the runner resolves the unit, so a
    # value and its unit always come from one profile (HLD §17.5, D56). A copy
    # taken here decoded an edited N→kN profile with the old scale and stored
    # raw 1500 as "1500 kN".
    from iaiops.core.runtime.sensor.binding import endpoint_profile

    client.iaiops_target = target
    client.iaiops_sensor_profile = endpoint_profile(target)


modbus_session = make_session(
    protocol="modbus",
    build=lambda target: _build_modbus_client(target),
    connect=_modbus_tx._connect_modbus,
    prepare=_prepare_modbus,
    close=lambda client: client.close(),
    translate=_translate_modbus,
)

s7_session = make_session(
    protocol="s7",
    build=lambda target: _build_s7_client(target),
    connect=lambda client, target: client.connect(),
    close=lambda client: client.disconnect(),
    translate=_translate_s7,
)

mc_session = make_session(
    protocol="mc",
    build=lambda target: _build_mc_client(target),
    connect=_mc_tx._connect_mc,
    close=lambda client: client.close(),
    translate=_translate_mc,
)

fins_session = make_session(
    protocol="fins",
    build=lambda target: _build_fins_client(target),
    connect=_fins_tx._connect_fins,
    close=lambda client: client.close(),
    translate=_translate_fins,
)

mqtt_session = make_session(
    protocol="mqtt",
    build=lambda target: _build_mqtt_client(target),
    connect=_mqtt_tx._connect_mqtt,
    close=_mqtt_tx._close_mqtt,
    translate=_translate_mqtt,
)


def _subscribe_tap(client, target, **_kwargs):
    """Attach a :class:`UnsTap` to an open client and subscribe.

    Stored on the client rather than returned because ``make_session`` yields the
    built object; ``_session_read_mqtt`` reads it back off. Subscribing to the
    endpoint's own ``topic`` (default ``#``) is what turns a broker connection
    into a data source.
    """
    from iaiops.connectors.sparkplug.tap import UnsTap

    tap = UnsTap(client, target)
    client.on_message = lambda _c, _u, msg: tap.on_message(msg.topic, bytes(msg.payload))
    from iaiops.connectors.sparkplug.transport import _subscribe_tap_ready

    _subscribe_tap_ready(client, target, tap)
    client.iaiops_uns_tap = tap


#: The collection session for MQTT/UNS. Distinct from ``mqtt_session`` on
#: purpose: that one hands back a bare connected client for one-shot reads, this
#: one additionally subscribes and keeps the last-value cache a scheduled read
#: needs. Both share the same build/connect/close.
mqtt_tap_session = make_session(
    protocol="mqtt",
    build=lambda target: _build_mqtt_client(target),
    connect=_mqtt_tx._connect_mqtt,
    prepare=_subscribe_tap,
    close=_mqtt_tx._close_mqtt,
    translate=_translate_mqtt,
    name="mqtt_tap_session",
)

eip_session = make_session(
    protocol="ethernetip",
    accept=("ethernetip", "eip"),
    build=lambda target: _build_eip_client(target),
    connect=lambda client, target: client.open(),
    close=lambda client: client.close(),
    translate=_translate_eip,
    name="eip_session",
)

ethercat_master = make_session(  # ethercat_master(target, map_pdo=True) maps PDOs too
    protocol="ethercat",
    build=lambda target: _build_ethercat_master(target),
    connect=_ethercat_tx._open_ethercat,
    prepare=_ethercat_tx._prepare_ethercat,
    close=lambda master: master.close(),
    translate=_translate_ethercat,
    name="ethercat_master",
)

# ``secsgem_session(target, timeout_s=10.0)`` waits for the communicating state.
secsgem_session = make_session(
    protocol="secsgem",
    validate=_secsgem_tx._require_secsgem_host,
    build=lambda target: _build_secsgem_host(target),
    connect=lambda handler, target: handler.enable(),
    prepare=_secsgem_tx._wait_communicating,
    close=lambda handler: handler.disable(),
    translate=_translate_secsgem,
)

# Built INSIDE the translated block: DCP(ip) binds an L2 raw socket in its
# constructor, so a no-CAP_NET_RAW PermissionError must teach, not raise raw.
profinet_dcp = make_session(
    protocol="profinet",
    build=lambda target: _build_profinet_dcp(target),
    build_in_session=True,
    close=_profinet_tx._close_profinet,
    translate=_translate_profinet,
    name="profinet_dcp",
)

# Built INSIDE the translated block: BAC0.lite(ip=...) binds UDP/47808 in its
# constructor, so a bind/permission failure is translated, not raised raw.
bacnet_session = make_session(
    protocol="bacnet",
    build=lambda target: _build_bacnet_network(target),
    build_in_session=True,
    close=_bacnet_tx._close_bacnet,
    translate=_bacnet_tx._translate_bacnet,
)

# Stateless HTTP (like MTConnect): build resolves base URL + flavor; no
# connect/close. The session still guards the protocol and translates failures.
iolink_session = make_session(
    protocol="iolink",
    build=lambda target: _build_iolink_client(target),
    translate=_translate_iolink,
)


class ConnectionManager:
    """Resolves OT endpoint targets from an AppConfig."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config

    @classmethod
    def from_config(cls, config: AppConfig | None = None) -> ConnectionManager:
        return cls(config or load_config())

    @property
    def config(self) -> AppConfig:
        return self._config

    def target(self, target_name: str | None = None) -> TargetConfig:
        """Return an endpoint by name, or the default (first) endpoint."""
        if target_name:
            return self._config.get_target(target_name)
        return self._config.default_target

    def session(self, target_name: str | None = None):
        """Return the protocol session for an endpoint with a stateful session.

        Protocols whose connectors are stateless/per-call (bacnet, ethercat,
        profinet, hart, mtconnect, ...) have no session here — asking for one
        raises a teaching error instead of falling back to the OPC UA session
        (whose guard would produce a misleading "not opcua" message).
        """
        from iaiops.core.runtime.capabilities import (
            UNSUPPORTED,
            get_capabilities,
            session_supported_protocols,
        )

        target = self.target(target_name)
        cap = get_capabilities(target.protocol)
        builder = cap.session_builder if cap else UNSUPPORTED
        if builder is UNSUPPORTED:
            supported = ", ".join(session_supported_protocols())
            raise OTConnectionError(
                f"Endpoint '{target.name}' is protocol '{target.protocol}', which "
                f"does not use a stateful session here — its connector is "
                f"stateless (opens and closes per call), so call its tools "
                f"directly. Protocols with sessions: {supported}.",
                endpoint=target.name,
                protocol=target.protocol,
            )
        return builder(target)

    def list_targets(self) -> list[str]:
        return [t.name for t in self._config.targets]
