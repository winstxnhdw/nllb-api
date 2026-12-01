from collections.abc import Generator, Iterable
from typing import override

from litestar import Litestar
from litestar.config.app import AppConfig
from litestar.plugins import InitPlugin
from litestar.plugins.opentelemetry import OpenTelemetryConfig
from opentelemetry.metrics import CallbackOptions, Observation, get_meter_provider

from server.typedefs import AppState


class TranslatorMetricsPlugin(InitPlugin):
    """
    Summary
    -------
    a Litestar plugin that registers translator metrics

    Parameters
    ----------
    opentelemetry_config (OpenTelemetryConfig)
        the OpenTelemetry configuration used to obtain the meter provider
    """

    __slots__ = ("meter_provider",)

    def __init__(self, opentelemetry_config: OpenTelemetryConfig) -> None:
        self.meter_provider = opentelemetry_config.meter_provider or get_meter_provider()

    def observe_translator(self, state: AppState) -> Generator[Iterable[Observation], CallbackOptions]:
        """
        Summary
        -------
        observes the translator's queue and model state

        Parameters
        ----------
        state (AppState)
            the application state containing the translator

        Yields
        ------
        observations (Iterable[Observation])
            the current translator measurements with associated labels
        """
        observations = [Observation(0)] * 4

        while True:
            translator = state.translator.get_translator()
            observations[0] = Observation(translator.num_queued_batches, {"nllb.model.property": "queued_batches"})
            observations[1] = Observation(translator.num_active_batches, {"nllb.model.property": "active_batches"})
            observations[2] = Observation(int(translator.model_is_loaded), {"nllb.model.property": "loaded"})
            observations[3] = Observation(translator.num_translators, {"nllb.model.property": "translators"})

            yield observations

    def on_startup(self, app: Litestar) -> None:
        """
        Summary
        -------
        registers translator metrics after the model starts

        Parameters
        ----------
        app (Litestar)
            the application instance
        """
        self.meter_provider.get_meter(__name__).create_observable_gauge(
            "nllb.model.measurement",
            [self.observe_translator(AppState(app.state))],
            "1",
            "Translation model measurements",
        )

    @override
    def on_app_init(self, app_config: AppConfig) -> AppConfig:
        """
        Summary
        -------
        registers the translator metrics startup hook

        Parameters
        ----------
        app_config (AppConfig)
            the application configuration

        Returns
        -------
        app_config (AppConfig)
            the application configuration
        """
        app_config.on_startup.append(self.on_startup)
        return app_config
