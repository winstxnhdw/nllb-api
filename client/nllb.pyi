from typing import Literal

# Use an implicit alias to support Python 3.9 without typing_extensions.
Language = Literal[  # noqa: PYI026
    "ace_Arab",
    "ace_Latn",
    "acm_Arab",
    "acq_Arab",
    "aeb_Arab",
    "afr_Latn",
    "ajp_Arab",
    "aka_Latn",
    "amh_Ethi",
    "apc_Arab",
    "arb_Arab",
    "ars_Arab",
    "ary_Arab",
    "arz_Arab",
    "asm_Beng",
    "ast_Latn",
    "awa_Deva",
    "ayr_Latn",
    "azb_Arab",
    "azj_Latn",
    "bak_Cyrl",
    "bam_Latn",
    "ban_Latn",
    "bel_Cyrl",
    "bem_Latn",
    "ben_Beng",
    "bho_Deva",
    "bjn_Arab",
    "bjn_Latn",
    "bod_Tibt",
    "bos_Latn",
    "bug_Latn",
    "bul_Cyrl",
    "cat_Latn",
    "ceb_Latn",
    "ces_Latn",
    "cjk_Latn",
    "ckb_Arab",
    "crh_Latn",
    "cym_Latn",
    "dan_Latn",
    "deu_Latn",
    "dik_Latn",
    "dyu_Latn",
    "dzo_Tibt",
    "ell_Grek",
    "eng_Latn",
    "epo_Latn",
    "est_Latn",
    "eus_Latn",
    "ewe_Latn",
    "fao_Latn",
    "fij_Latn",
    "fin_Latn",
    "fon_Latn",
    "fra_Latn",
    "fur_Latn",
    "fuv_Latn",
    "gla_Latn",
    "gle_Latn",
    "glg_Latn",
    "grn_Latn",
    "guj_Gujr",
    "hat_Latn",
    "hau_Latn",
    "heb_Hebr",
    "hin_Deva",
    "hne_Deva",
    "hrv_Latn",
    "hun_Latn",
    "hye_Armn",
    "ibo_Latn",
    "ilo_Latn",
    "ind_Latn",
    "isl_Latn",
    "ita_Latn",
    "jav_Latn",
    "jpn_Jpan",
    "kab_Latn",
    "kac_Latn",
    "kam_Latn",
    "kan_Knda",
    "kas_Arab",
    "kas_Deva",
    "kat_Geor",
    "knc_Arab",
    "knc_Latn",
    "kaz_Cyrl",
    "kbp_Latn",
    "kea_Latn",
    "khm_Khmr",
    "kik_Latn",
    "kin_Latn",
    "kir_Cyrl",
    "kmb_Latn",
    "kmr_Latn",
    "kon_Latn",
    "kor_Hang",
    "lao_Laoo",
    "lij_Latn",
    "lim_Latn",
    "lin_Latn",
    "lit_Latn",
    "lmo_Latn",
    "ltg_Latn",
    "ltz_Latn",
    "lua_Latn",
    "lug_Latn",
    "luo_Latn",
    "lus_Latn",
    "lvs_Latn",
    "mag_Deva",
    "mai_Deva",
    "mal_Mlym",
    "mar_Deva",
    "min_Latn",
    "mkd_Cyrl",
    "plt_Latn",
    "mlt_Latn",
    "mni_Beng",
    "khk_Cyrl",
    "mos_Latn",
    "mri_Latn",
    "mya_Mymr",
    "nld_Latn",
    "nno_Latn",
    "nob_Latn",
    "npi_Deva",
    "nso_Latn",
    "nus_Latn",
    "nya_Latn",
    "oci_Latn",
    "gaz_Latn",
    "ory_Orya",
    "pag_Latn",
    "pan_Guru",
    "pap_Latn",
    "pes_Arab",
    "pol_Latn",
    "por_Latn",
    "prs_Arab",
    "pbt_Arab",
    "quy_Latn",
    "ron_Latn",
    "run_Latn",
    "rus_Cyrl",
    "sag_Latn",
    "san_Deva",
    "scn_Latn",
    "shn_Mymr",
    "sin_Sinh",
    "slk_Latn",
    "slv_Latn",
    "smo_Latn",
    "sna_Latn",
    "snd_Arab",
    "som_Latn",
    "sot_Latn",
    "spa_Latn",
    "als_Latn",
    "srd_Latn",
    "srp_Cyrl",
    "ssw_Latn",
    "sun_Latn",
    "swe_Latn",
    "swh_Latn",
    "szl_Latn",
    "tam_Taml",
    "tat_Cyrl",
    "tel_Telu",
    "tgk_Cyrl",
    "tgl_Latn",
    "tha_Thai",
    "tir_Ethi",
    "taq_Latn",
    "taq_Tfng",
    "tpi_Latn",
    "tsn_Latn",
    "tso_Latn",
    "tuk_Latn",
    "tum_Latn",
    "tur_Latn",
    "twi_Latn",
    "tzm_Tfng",
    "uig_Arab",
    "ukr_Cyrl",
    "umb_Latn",
    "urd_Arab",
    "uzn_Latn",
    "vec_Latn",
    "vie_Latn",
    "war_Latn",
    "wol_Latn",
    "xho_Latn",
    "ydd_Hebr",
    "yor_Latn",
    "yue_Hant",
    "zho_Hans",
    "zho_Hant",
    "zsm_Latn",
    "zul_Latn",
]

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
