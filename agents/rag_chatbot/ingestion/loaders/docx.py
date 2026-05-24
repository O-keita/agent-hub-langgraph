from langchain_community.document_loaders import Docx2txtLoader


def load_docx(file_path: str) -> list:
    loader = Docx2txtLoader(file_path)
    return loader.load()
