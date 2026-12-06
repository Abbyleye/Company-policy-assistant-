import re


def normalize_quote(value: str) -> str:
    """Normalize Markdown formatting and whitespace for comparison."""
    value = re.sub(r"(\*\*|__|~~|[*_`])", "", value)
    return re.sub(r"\s+", " ", value).strip().casefold()


def canonicalize_quote(source_text: str, proposed_quote: str) -> str:
    """
    Verify a proposed quotation against the source and return
    the exact original source wording.
    """
    needle = normalize_quote(proposed_quote)

    if not needle:
        raise ValueError("Citation quotation is empty.")

    # Prefer returning the exact original source line.
    for line in source_text.splitlines():
        if needle in normalize_quote(line):
            return line.strip()

    # Support quotations spanning multiple source lines.
    if needle in normalize_quote(source_text):
        return source_text.strip()

    raise ValueError(
        "The proposed quotation does not match the source document."
    )
