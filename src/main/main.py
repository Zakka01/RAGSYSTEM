import os
from src.chunking.markdown_splitter import MdSplitter
from src.chunking.code_splitter import CodeSplitter
from src.models.config import IndexConfig


def explore_files() -> tuple[list[str], list[str]]:

    root_dir = "data/raw/vllm-0.10.1/docs/api"
    py_files = []
    md_files = []

    try:
        for dir_path, dir_names, file_names in os.walk(root_dir):
            for file in file_names:

                if file.endswith(".py"):
                    py_files.append(os.path.join(dir_path, file))

                elif file.endswith(".md"):
                    md_files.append(os.path.join(dir_path, file))

    except Exception as err:
        print(f"ERROR: {err}")

    return md_files, py_files


def index(max_chunk_size: int = 2000):

    try :
        config = IndexConfig(max_chunk_size=max_chunk_size)
        md_files, py_files = explore_files()
        markdown_chunking = MdSplitter(config, md_files)
        code_chunking = CodeSplitter(config, py_files)

        markdown_chunking.prepare_documents()
        code_chunking.prepare_documents()
    except Exception as err:
        print(f"ERROR: {err}")


