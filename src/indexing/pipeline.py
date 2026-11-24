import os
from src.models.config import IndexConfig
from .chunker import MarkdownChunker, CodeChunker
from src.indexing.indexer import BM25Scoring
from langchain_core.documents import Document



documents = [
    Document(
        page_content="GPU memory management controls GPU memory allocation.",
        metadata={"file_path": "docs/gpu.md"}
    ),
    Document(
        page_content="GPU memory allocation requires available memory.",
        metadata={"file_path": "docs/allocation.md"}
    ),
    Document(
        page_content="CPU scheduling manages process execution.",
        metadata={"file_path": "docs/cpu.md"}
    ),
    Document(
        page_content="GPU scheduling coordinates GPU tasks and execution.",
        metadata={"file_path": "docs/scheduling.md"}
    ),
    Document(
        page_content="Memory management handles memory allocation and deallocation.",
        metadata={"file_path": "docs/memory.md"}
    ),
]

class Pipeline:
    
    def __init__(self, max_chunk_size):
        self.max_chunk_size = max_chunk_size
        self.py_files = []
        self.md_files = []
        self.root_dir = "data/raw/vllm-0.10.1/docs/api"



    def simulate(self) -> None:
        config = IndexConfig(max_chunk_size=self.max_chunk_size)

        self.load_files()

        markdown_chunker = MarkdownChunker(config, self.md_files)
        code_chunker = CodeChunker(config, self.py_files)

        markdown_chunker.prepare_documents()
        code_chunker.prepare_documents()

        # bm25Idx = BM25Scoring(markdown_chunker.documents, 0, 0)
        bm25Idx = BM25Scoring(documents)
        bm25Idx.simulate()



    def load_files(self) -> None:

        try:
            for dir_path, dir_names, file_names in os.walk(self.root_dir):
                for file in file_names:

                    if file.endswith(".py"):
                        self.py_files.append(os.path.join(dir_path, file))

                    elif file.endswith(".md"):
                        self.md_files.append(os.path.join(dir_path, file))

        except Exception as err:
            print(f"ERROR: {err}")

