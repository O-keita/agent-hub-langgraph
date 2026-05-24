from langchain_community.document_loaders import TextLoader


def load_txt(file_path: str) -> list:
    loader = TextLoader(file_path, encoding="utf-8")
    return loader.load()
