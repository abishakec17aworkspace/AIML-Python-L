
from pathlib import Path
from dataclasses import dataclass, field
from uuid import uuid4


# 1. Define the structure of a document
@dataclass
class Document:

    id: str
    content: str
    source: str

    metadata: dict = field(default_factory=dict)


# 2. Define supported file extensions
SUPPORTED_EXTENSIONS = {".txt", ".md"}


# 3. Load a single document
def load_single_document(file_path: Path) -> Document:

    try:
        content = file_path.read_text(
            encoding="utf-8-sig"
        )

    except (OSError, UnicodeError) as error:
        raise RuntimeError(
            f"Unable to read {file_path}: {error}"
        ) from error

    content = content.strip()

    if not content:
        raise ValueError(
            f"Document is empty: {file_path}"
        )

    document = Document(
        id=str(uuid4()),
        content=content,
        source=str(file_path.resolve()),
        metadata={
            "file_name": file_path.name,
            "file_type": file_path.suffix.lower(),
            "file_size": file_path.stat().st_size
        }
    )

    return document


# 4. Load all documents from a directory
def load_documents(directory: str) -> list[Document]:

    folder_path = Path(directory)

    if not folder_path.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory}"
        )

    if not folder_path.is_dir():
        raise NotADirectoryError(
            f"Expected a directory: {directory}"
        )

    documents = []

    # Find supported files recursively
    files = sorted(
        file_path
        for file_path in folder_path.rglob("*")
        if (
            file_path.is_file()
            and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
        )
    )

    for file_path in files:

        try:
            document = load_single_document(file_path)

            documents.append(document)

            print(f"Loaded: {file_path.name}")

        except (RuntimeError, ValueError) as error:

            print(f"Skipped: {error}")

    return documents
