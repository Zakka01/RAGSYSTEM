from langchain_text_splitters import MarkdownTextSplitter, PythonCodeTextSplitter
from langchain_core.documents import Document
from src.models.config import IndexConfig



class MarkdownChunker:

    def __init__(self, config: IndexConfig, md_files: list) -> None:
        self.config: IndexConfig = config
        self.files: list = md_files
        self.documents: list = []
        self.markdown_splitter: MarkdownTextSplitter = MarkdownTextSplitter(
            chunk_size=config.max_chunk_size,
            chunk_overlap=0,
            add_start_index=True
        )


    def slicing_fallback(self, doc: Document) -> None:
        content = doc.page_content
        metadata = doc.metadata
        orginal_start_index = metadata["start_index"]
        file = metadata["file_path"]

        for i in range(0, len(content), self.config.max_chunk_size):
            part = content[i:i + self.config.max_chunk_size]

            new_start_index = orginal_start_index + i
            new_end_index = new_start_index + len(part)

            new_metadata = {
                "file_path": file,
                "first_character_index": new_start_index,
                "last_character_index": new_end_index,
            }

            new_doc = Document(
                page_content=part,
                metadata=new_metadata
            )

            self.documents.append(new_doc)


    def prepare_documents(self) -> None:

        for file in self.files:
            with open(file, "r") as f:
                content = f.read()
                self.split(file, content)

        self.validate_documents()


    def split(self, file: str, content: str):
        documents = self.markdown_splitter.create_documents(
            [content],
            metadatas=[{"file_path": file}]
        )

        for doc in documents:
            start_idx = doc.metadata["start_index"]
            end_idx = start_idx + len(doc.page_content)

            doc.metadata = {
                "file_path": file,
                "first_character_index": start_idx,
                "last_character_index": end_idx
            }

            self.documents.append(doc)


    def validate_documents(self) -> None:
        docs = self.documents.copy()
        for doc in docs:
            if len(doc.page_content) > self.config.max_chunk_size:
                self.slicing_fallback(doc)
                self.documents.remove(doc)

            elif doc.page_content.strip() == "":
                self.documents.remove(doc)


class CodeChunker:

    def __init__(self, config: IndexConfig, py_files: list) -> None:
        self.config: IndexConfig = config
        self.files: list = py_files
        self.documents: list = []
        self.code_splitter: PythonCodeTextSplitter = PythonCodeTextSplitter(
            chunk_size=self.config.max_chunk_size,
            chunk_overlap = 0,
            add_start_index=True
        )

    def slicing_fallback(self, doc: Document) -> None:
        content = doc.page_content
        metadata = doc.metadata
        orginal_start_index = metadata["start_index"]
        file = metadata["file_path"]

        for i in range(0, len(content), self.config.max_chunk_size):
            part = content[i:i + self.config.max_chunk_size]

            new_start_index = orginal_start_index + i
            new_end_index = new_start_index + len(part)

            new_metadata = {
                "file_path": file,
                "first_character_index": new_start_index,
                "last_character_index": new_end_index,
            }

            new_doc = Document(
                page_content=part,
                metadata=new_metadata
            )

            self.documents.append(new_doc)

    def prepare_documents(self) -> None:
        for file in self.files:
            with open(file, "r") as f:
                content = f.read()
                self.split(file, content)

        self.validate_documents()


    def split(self, file: str, content: str):
        documents = self.code_splitter.create_documents(
            [content],
            metadatas=[{"file_path": file}]
        )
        print("documents generated")

        for doc in documents:
            start_idx = doc.metadata["start_index"]
            end_idx = start_idx + len(doc.page_content)

            doc.metadata = {
                "file_path": file,
                "first_character_index": start_idx,
                "last_character_index": end_idx
            }

            self.documents.append(doc)

    def validate_documents(self) -> None:
        docs = self.documents.copy()
        for doc in docs:

            if len(doc.page_content) > self.config.max_chunk_size:
                self.slicing_fallback(doc)
                self.documents.remove(doc)

            elif doc.page_content.strip() == "":
                self.documents.remove(doc)

