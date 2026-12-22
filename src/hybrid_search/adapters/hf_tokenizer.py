"""TokenCounter adapter backed by a Hugging Face `tokenizers` (>= 1.0) tokenizer."""

from tokenizers import Tokenizer


class HFTokenCounter:
    """Counts tokens with the tokenizer of a Hugging Face model (e.g. BAAI/bge-small-en-v1.5).

    Downloads only tokenizer.json on first use (cached by Hugging Face), no model weights.
    """

    def __init__(self, model_name: str) -> None:
        # tokenizers 1.0: a Tokenizer holds the settings; compile() builds the immutable encoder.
        self._tokenizer = Tokenizer.from_pretrained(model_name).compile()

    def count(self, text: str) -> int:
        """Return the token count of text, with [CLS] and [SEP]: they use model positions too."""
        # bge's tokenizer.json ships with truncation at 512. Passing None disables it here,
        # otherwise every long document would count as 512 and the share over the limit
        # would silently read 0 %.
        encoding = self._tokenizer.encode(
            text, add_special_tokens=True, truncation=None, padding=None
        )
        return len(encoding)
