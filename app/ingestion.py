from pathlib import Path
import re


# Find numbered top-level Markdown headings such as:
# ## 1. Eligibility
# ## 2 Entitlement

SECTION_PATTERN = re.compile(
    r"^##\s+(\d+)\.?\s+(.+?)\s*$",
    re.MULTILINE
)


def parse_policy_file(file_path: Path) -> list[dict]:
    """
    Read one policy document and extract its numbered sections.

    Each section becomes a separate searchable chunk.
    Original policy wording is preserved for citations.
    """

    content = file_path.read_text(encoding="utf-8")

    headings = list(SECTION_PATTERN.finditer(content))

    if not headings:
        raise ValueError(
            f"No numbered sections found in {file_path.name}"
        )

    doc_id = file_path.stem
    chunks = []

    for index, heading in enumerate(headings):

        section_number = heading.group(1)
        section_title = heading.group(2).strip()

        # Start immediately after the section heading.
        start = heading.end()

        # Stop before the next numbered section.
        if index + 1 < len(headings):
            end = headings[index + 1].start()
        else:
            end = len(content)

        section_text = content[start:end].strip()

        if not section_text:
            raise ValueError(
                f"Empty section {section_number} "
                f"in {file_path.name}"
            )

        chunks.append({
            "doc_id": doc_id,
            "section": section_number,
            "section_title": section_title,
            "text": section_text
        })

    return chunks


def load_documents(
    documents_dir: str = "documents"
) -> list[dict]:
    """
    Load all Markdown policy documents.

    Returns a list of searchable policy sections.
    """

    folder = Path(documents_dir)

    if not folder.exists():
        raise FileNotFoundError(
            f"Documents folder not found: {folder}"
        )

    files = sorted(folder.glob("*.md"))

    if not files:
        raise FileNotFoundError(
            f"No Markdown policy files found in {folder}"
        )

    all_chunks = []

    for file_path in files:

        document_chunks = parse_policy_file(file_path)

        all_chunks.extend(document_chunks)

    if not all_chunks:
        raise ValueError("No policy sections were extracted.")

    return all_chunks
