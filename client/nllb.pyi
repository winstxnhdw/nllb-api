from server.typedefs import Language

class ClientError(Exception): ...
class ApiError(Exception): ...

class LanguagePrediction:
    @property
    def language(self) -> Language: ...
    @property
    def confidence(self) -> float: ...

class TranslatorClient:
    def __init__(
        self,
        base_url: str = "https://winstxnhdw-nllb-api.hf.space",
        *,
        auth_token: str | None = None,
        http_proxy: str | None = None,
        https_proxy: str | None = None,
        no_proxy: str | None = None,
    ) -> None: ...
    def load_model(self, *, keep_cache: bool = False) -> bool: ...
    def unload_model(self, *, to_cpu: bool = False) -> bool: ...
    def translate(self, text: str, *, source: Language, target: Language) -> str: ...
    def count_tokens(self, text: str) -> int: ...
    def detect_language(
        self,
        text: str,
        *,
        fast_model_confidence_threshold: float = 0.85,
        accurate_model_confidence_threshold: float = 0.35,
    ) -> LanguagePrediction: ...

class AsyncTranslatorClient:
    def __init__(
        self,
        base_url: str = "https://winstxnhdw-nllb-api.hf.space",
        *,
        auth_token: str | None = None,
        http_proxy: str | None = None,
        https_proxy: str | None = None,
        no_proxy: str | None = None,
    ) -> None: ...
    async def load_model(self, *, keep_cache: bool = False) -> bool: ...
    async def unload_model(self, *, to_cpu: bool = False) -> bool: ...
    async def translate(self, text: str, *, source: Language, target: Language) -> str: ...
    async def count_tokens(self, text: str) -> int: ...
    async def detect_language(
        self,
        text: str,
        *,
        fast_model_confidence_threshold: float = 0.85,
        accurate_model_confidence_threshold: float = 0.35,
    ) -> LanguagePrediction: ...
