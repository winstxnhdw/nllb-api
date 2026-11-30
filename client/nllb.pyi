from server.typedefs import Language

class ClientError(Exception):
    """
    Summary
    -------
    an error raised when initializing a client
    """

class ApiError(Exception):
    """
    Summary
    -------
    an error raised when a request or response cannot be processed
    """

class LanguagePrediction:
    """
    Summary
    -------
    the result of language detection
    """

    @property
    def language(self) -> Language:
        """
        Summary
        -------
        the detected language code
        """

    @property
    def confidence(self) -> float:
        """
        Summary
        -------
        the confidence score of the detected language
        """

class TranslatorClient:
    """
    Summary
    -------
    a synchronous client for the NLLB API
    """

    def __init__(
        self,
        base_url: str = "https://winstxnhdw-nllb-api.hf.space",
        *,
        auth_token: str | None = None,
        http_proxy: str | None = None,
        https_proxy: str | None = None,
        no_proxy: str | None = None,
    ) -> None:
        """
        Summary
        -------
        initialize the translation client

        Parameters
        ----------
        base_url (str)
            the API base URL

        auth_token (str | None)
            the admin token sent in the Authorization header

        http_proxy (str | None)
            the proxy URL for HTTP requests

        https_proxy (str | None)
            the proxy URL for HTTPS requests

        no_proxy (str | None)
            the hosts excluded from proxying
        """

    def load_model(self, *, keep_cache: bool = False) -> bool:
        """
        Summary
        -------
        load the translation model

        Parameters
        ----------
        keep_cache (bool)
            whether to keep the model cache in RAM

        Returns
        -------
        success (bool)
            whether the API returned a successful status
        """

    def unload_model(self, *, to_cpu: bool = False) -> bool:
        """
        Summary
        -------
        unload the translation model

        Parameters
        ----------
        to_cpu (bool)
            whether to move the model to CPU when unloading

        Returns
        -------
        success (bool)
            whether the API returned a successful status
        """

    def translate(self, text: str, *, source: Language, target: Language) -> str:
        """
        Summary
        -------
        translate text from a source language to a target language

        Parameters
        ----------
        text (str)
            the source text to translate

        source (Language)
            the FLORES-200 source language code

        target (Language)
            the FLORES-200 target language code

        Returns
        -------
        translated_text (str)
            the translated text
        """

    def count_tokens(self, text: str) -> int:
        """
        Summary
        -------
        count the translation tokens in the input text

        Parameters
        ----------
        text (str)
            the input text

        Returns
        -------
        count (int)
            the number of tokens
        """

    def detect_language(
        self,
        text: str,
        *,
        fast_model_confidence_threshold: float = 0.85,
        accurate_model_confidence_threshold: float = 0.35,
    ) -> LanguagePrediction:
        """
        Summary
        -------
        detect the language of the input text

        Parameters
        ----------
        text (str)
            the input text

        fast_model_confidence_threshold (float)
            the confidence threshold for the fast model

        accurate_model_confidence_threshold (float)
            the confidence threshold for the accurate model

        Returns
        -------
        prediction (LanguagePrediction)
            the detected language and its confidence score
        """

class AsyncTranslatorClient:
    """
    Summary
    -------
    an asynchronous client for the NLLB API
    """

    def __init__(
        self,
        base_url: str = "https://winstxnhdw-nllb-api.hf.space",
        *,
        auth_token: str | None = None,
        http_proxy: str | None = None,
        https_proxy: str | None = None,
        no_proxy: str | None = None,
    ) -> None:
        """
        Summary
        -------
        initialize the translation client

        Parameters
        ----------
        base_url (str)
            the API base URL

        auth_token (str | None)
            the admin token sent in the Authorization header

        http_proxy (str | None)
            the proxy URL for HTTP requests

        https_proxy (str | None)
            the proxy URL for HTTPS requests

        no_proxy (str | None)
            the hosts excluded from proxying
        """

    async def load_model(self, *, keep_cache: bool = False) -> bool:
        """
        Summary
        -------
        load the translation model

        Parameters
        ----------
        keep_cache (bool)
            whether to keep the model cache in RAM

        Returns
        -------
        success (bool)
            whether the API returned a successful status
        """

    async def unload_model(self, *, to_cpu: bool = False) -> bool:
        """
        Summary
        -------
        unload the translation model

        Parameters
        ----------
        to_cpu (bool)
            whether to move the model to CPU when unloading

        Returns
        -------
        success (bool)
            whether the API returned a successful status
        """

    async def translate(self, text: str, *, source: Language, target: Language) -> str:
        """
        Summary
        -------
        translate text from a source language to a target language

        Parameters
        ----------
        text (str)
            the source text to translate

        source (Language)
            the FLORES-200 source language code

        target (Language)
            the FLORES-200 target language code

        Returns
        -------
        translated_text (str)
            the translated text
        """

    async def count_tokens(self, text: str) -> int:
        """
        Summary
        -------
        count the translation tokens in the input text

        Parameters
        ----------
        text (str)
            the input text

        Returns
        -------
        count (int)
            the number of tokens
        """

    async def detect_language(
        self,
        text: str,
        *,
        fast_model_confidence_threshold: float = 0.85,
        accurate_model_confidence_threshold: float = 0.35,
    ) -> LanguagePrediction:
        """
        Summary
        -------
        detect the language of the input text

        Parameters
        ----------
        text (str)
            the input text

        fast_model_confidence_threshold (float)
            the confidence threshold for the fast model

        accurate_model_confidence_threshold (float)
            the confidence threshold for the accurate model

        Returns
        -------
        prediction (LanguagePrediction)
            the detected language and its confidence score
        """
