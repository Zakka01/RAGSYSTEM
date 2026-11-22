import os
from src.models.config import IndexConfig
from .chunker import MarkdownChunker, CodeChunker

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

        print(markdown_chunker.documents)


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

