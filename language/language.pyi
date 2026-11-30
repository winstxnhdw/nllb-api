from server.typedefs import Language

class Prediction:
    @property
    def language(self) -> Language: ...
    @property
    def confidence(self) -> float: ...

class LanguageDetector:
    def __init__(self) -> None: ...
    def detect(
        self,
        text: str,
        *,
        fasttext_confidence_threshold: float,
        lingua_confidence_threshold: float,
    ) -> Prediction: ...
