from collections.abc import Generator, Iterable
from os import statvfs
from pathlib import Path

from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.instrumentation.system_metrics import SystemMetricsInstrumentor
from opentelemetry.metrics import CallbackOptions, Observation, set_meter_provider
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import ExplicitBucketHistogramAggregation, View
from opentelemetry.sdk.resources import SERVICE_INSTANCE_ID, SERVICE_NAME, OTELResourceDetector, Resource


def get_filesystem_usage() -> Generator[Iterable[Observation], CallbackOptions]:
    """
    Summary
    -------
    callback function to observe system filesystem usage metrics

    Yields
    ------
    observations (Iterable[Observation])
        filesystem usage observations with associated labels
    """
    observations = [Observation(0)] * 3

    with Path("/proc/mounts").open() as mounts:
        device, mountpoint, filesystem_type, filesystem_mode, *__ = next(
            mount for line in mounts if (mount := line.split(maxsplit=4))[1] == "/"
        )

    labels_base = {
        "system.filesystem.device": device,
        "system.filesystem.mountpoint": mountpoint,
        "system.filesystem.type": filesystem_type,
        "system.filesystem.mode": filesystem_mode,
    }

    while True:
        usage = statvfs("/")

        observations[0] = Observation(
            (usage.f_blocks - usage.f_bfree) * usage.f_frsize,
            labels_base | {"system.filesystem.state": "used"},
        )

        observations[1] = Observation(
            usage.f_bavail * usage.f_frsize,
            labels_base | {"system.filesystem.state": "free"},
        )

        observations[2] = Observation(
            (usage.f_bfree - usage.f_bavail) * usage.f_frsize,
            labels_base | {"system.filesystem.state": "reserved"},
        )

        yield observations


def instrument_system_metrics(meter_provider: MeterProvider) -> None:
    """
    Summary
    -------
    registers filesystem and process metrics with the provider

    Parameters
    ----------
    meter_provider (MeterProvider)
        the provider used to register the metrics
    """
    system_metrics_config = {
        "process.cpu.time": ["user", "system"],
        "process.cpu.utilization": None,
        "process.memory.usage": None,
        "process.memory.virtual": None,
        "process.open_file_descriptor.count": None,
        "process.runtime.memory": ["rss", "vms"],
        "process.runtime.cpu.time": ["user", "system"],
        "process.runtime.gc_count": None,
        "cpython.gc.collections": None,
        "process.runtime.thread_count": None,
        "process.runtime.cpu.utilization": None,
        "system.filesystem.usage": None,
    }

    meter_provider.get_meter(__name__).create_observable_up_down_counter(
        "system.filesystem.usage",
        [get_filesystem_usage()],
        "By",
        "System filesystem usage",
    )

    system_metrics_instrumentor = SystemMetricsInstrumentor(config=system_metrics_config)
    system_metrics_instrumentor.instrument(meter_provider=meter_provider)


def get_meter_provider(*, otlp_service_name: str, otlp_service_instance_id: str) -> MeterProvider:
    """
    Summary
    -------
    creates and configures a MeterProvider for OpenTelemetry metrics with OTLP exporter

    Parameters
    ----------
    otlp_service_name (str)
        the service name to be used in the OpenTelemetry resource

    otlp_service_instance_id (str)
        the service instance ID to be used in the OpenTelemetry resource

    Returns
    -------
    meter_provider (MeterProvider)
        the configured MeterProvider instance
    """
    bucket_aggregation = (
        0.005,
        0.01,
        0.025,
        0.05,
        0.075,
        0.1,
        0.25,
        0.5,
        0.75,
        1,
        2.5,
        3,
        3.5,
        4,
        4.5,
        5,
        7.5,
        10,
        20,
        30,
        60,
        90,
        120,
        180,
        300,
        600,
        900,
    )

    resource = Resource({SERVICE_NAME: otlp_service_name, SERVICE_INSTANCE_ID: otlp_service_instance_id})
    view = View(
        instrument_name="http.server.request.duration",
        aggregation=ExplicitBucketHistogramAggregation(bucket_aggregation),
    )

    meter_provider = MeterProvider(
        [PeriodicExportingMetricReader(OTLPMetricExporter())],
        resource.merge(OTELResourceDetector().detect()),
        views=[view],
    )

    instrument_system_metrics(meter_provider)
    set_meter_provider(meter_provider)

    return meter_provider
