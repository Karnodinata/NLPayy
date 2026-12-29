"""Komponen Bridge NATS + Pluggable Serializer (Siap untuk JSON in -> Protobuf out Ripple10)."""


def __getattr__(name: str):
    if name == "NatsNlpBridge":
        from components.bridge.nats_adapter import NatsNlpBridge

        return NatsNlpBridge
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["NatsNlpBridge"]
