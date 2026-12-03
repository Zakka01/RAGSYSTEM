import math, re, json, os, ast, io, tokenize
from collections import defaultdict
from src.models.config import IndexConfig
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownTextSplitter, PythonCodeTextSplitter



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
        try:
            for file in self.files:
                with open(file, "r") as f:
                    content = f.read()
                    self.split(file, content)
        except Exception as err:
            print(f"ERROR: {err}")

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



# class CodeChunker:

#     def __init__(self, config: IndexConfig, py_files: list) -> None:
#         self.config: IndexConfig = config
#         self.files: list = py_files
#         self.documents: list = []
#         self.initv_docs = []

#         self.python_code_splitter: PythonCodeTextSplitter = PythonCodeTextSplitter(
#             chunk_size=config.max_chunk_size,
#             chunk_overlap=0,
#             add_start_index=True
#         )


#     def fallback_splitter(self, long_chunk, file, first_index):
#         documents = self.python_code_splitter.create_documents(
#             [long_chunk],
#             metadatas=[{"file_path": file}]
#         )

#         for doc in documents:
#             start_idx = first_index + doc.metadata["start_index"]
#             end_idx = start_idx + len(doc.page_content)
#             doc.metadata = {
#                 "file_path": file,
#                 "first_character_index": start_idx,
#                 "last_character_index": end_idx
#             }
#             self.initv_docs.append(doc)


#     def merge_small_docs(self, file, content):
#         saved_chunk = ""
#         first_index = None
#         last_index = None

#         for doc in self.initv_docs:
#             start = doc.metadata["first_character_index"]
#             end = doc.metadata["last_character_index"]

#             if first_index is None:
#                 first_index = start

#             candidate = content[first_index:end]

#             if len(candidate) > self.config.max_chunk_size:
#                 if saved_chunk:
#                     self.documents.append(Document(
#                         page_content=saved_chunk,
#                         metadata={
#                             "file_path": file,
#                             "first_character_index": first_index,
#                             "last_character_index": last_index,
#                         }
#                     ))

#                 first_index = start

#             saved_chunk = content[first_index:end]
#             last_index = end

#         if saved_chunk:
#             self.documents.append(Document(
#                 page_content=saved_chunk,
#                 metadata={
#                     "file_path": file,
#                     "first_character_index": first_index,
#                     "last_character_index": last_index,
#                 }
#             ))
               
                
#     def get_lines_offsets(self, content) -> list:
#         lines = content.splitlines(keepends=True)

#         line_offsets = []
#         current_offset = 0

#         for line in lines:
#             line_offsets.append(current_offset)
#             current_offset += len(line)

#         return line_offsets


#     def process_node(self, node, content, line_offsets, file) -> None:
#         chunk = ast.get_source_segment(content, node)

#         first_index = line_offsets[node.lineno - 1] + node.col_offset
#         end_index = first_index + len(chunk)
#         metadata = {
#             "file_path": file,
#             "first_character_index": first_index,
#             "last_character_index": end_index,
#         }

#         if len(chunk) <= self.config.max_chunk_size:
#             self.initv_docs.append(Document(page_content=chunk, metadata=metadata))
#             return

#         # fallback splitter 
#         self.fallback_splitter(
#             long_chunk=chunk,
#             file=file,
#             first_index=first_index
#         )


#     def extract_code(self, file: str, content: str):
#         tree = ast.parse(content)
#         line_offsets = self.get_lines_offsets(content)

#         for node in tree.body:
#             self.process_node(node, content, line_offsets, file)

#         self.merge_small_docs(file, content)


#     def prepare_documents(self) -> None:
#         try:

#             for file in self.files:
#                 with open(file, "r") as f:
#                     content = f.read()
#                     self.extract_code(file, content)
#                     self.initv_docs = []

#         except Exception as err:
#             print(f"ERROR: {err}")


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
        try:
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
        except Exception as err:
            print(f"ERROR: {err}")


    def prepare_documents(self) -> None:
        try:
            for file in self.files:
                with open(file, "r") as f:
                    content = f.read()
                    self.split(file, content)
        except Exception as err:
            print(f"ERROR: {err}")

        self.validate_documents()


    def split(self, file: str, content: str):
        try:
            documents = self.code_splitter.create_documents(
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

        except Exception as err:
            print(f"ERROR: {err}")


    def validate_documents(self) -> None:
        try:

            docs = self.documents.copy()
            for doc in docs:

                if len(doc.page_content) > self.config.max_chunk_size:
                    self.slicing_fallback(doc)
                    self.documents.remove(doc)

                elif doc.page_content.strip() == "":
                    self.documents.remove(doc)

        except Exception as err:
            print(f"ERROR: {err}")


class IndexingPipeline:
    
    def __init__(self, max_chunk_size):
        self.max_chunk_size = max_chunk_size

        self.root_dir = "data/raw/vllm-0.10.1"
        self.py_files = []
        self.md_files = []

        self.documents = []

        self.vocab_statics = {}
        self.documents_statics = []
        self.global_statics = {}

        self.filepath = "./data/processed/results_indexed_docs.json"


    def load_files(self) -> None:
        for dir_path, dir_names, file_names in os.walk(self.root_dir):
            for file in file_names:

                if file.endswith(".py"):
                    self.py_files.append(os.path.join(dir_path, file))

                elif file.endswith(".md"):
                    self.md_files.append(os.path.join(dir_path, file))



    def get_avg_doc_length(self) -> float | int:
        counter = 0

        for doc in self.documents_statics:
            counter += doc["document_length"]

        if len(self.documents) == 0:
            return 0

        return round(counter/len(self.documents), 3)


    def get_term_frequency(self, pieces) -> dict:
        tf_dict = defaultdict(int)

        for piece in pieces:
            tf_dict[piece] += 1

        return dict(tf_dict)


    def get_documents_statics(self, doc: Document, pieces: list[str]) -> None:
        self.documents_statics.append({
            "document": doc.page_content,
            "metadata": doc.metadata,
            "document_length": len(pieces),
            "TF_each_word": self.get_term_frequency(pieces)
        })


    def calculate_document_frequency(self, doc: Document, pieces: list[str]) -> None:
        for piece in set(pieces):
            self.vocab_statics.setdefault(piece, {"df": 0})["df"] += 1


    def calculate_inverse_df(self, term: str) -> None:
        term_df = self.vocab_statics[term]["df"]
        N = len(self.documents)
        fraction = 1 + (N - term_df + 0.5) / (term_df + 0.5)
        result = math.log(fraction)

        self.vocab_statics[term]["idf"] = result


    def get_global_length_statics(self) -> None:
        self.global_statics["total_number_of_docs"] = len(self.documents)
        self.global_statics["avg_docs_length"] = self.get_avg_doc_length()


    def tokenize_md_chunk(self, chunk: str) -> list[str]:
        terms = re.findall(r"\b[a-zA-Z0-9_'.]+\b", chunk.lower())
        
        for piece in terms.copy():
            if "." in piece or "_" in piece:
                terms.extend(part for part in re.split(r"[._]", piece) if part)

        return terms


    def tokenize_py_chunk(self, code: str) -> list[str]:
        terms = re.findall(
            r"[a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*|[0-9]+(?:\.[0-9]+)?",
            code.lower()
        )

        for piece in terms.copy():
            if "." in piece or "_" in piece:
                terms.extend(part for part in re.split(r"[._]", piece) if part)

        return terms


    def save_data(self) -> None:
        data = {
            "global_statics": self.global_statics,
            "documents_statics": self.documents_statics,
            "vocab_statics": self.vocab_statics
        }

        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)

        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        print("Ingestion complete! Indices saved under data/processed/")


    def simulate(self) -> None:
        try:

            config = IndexConfig(max_chunk_size=self.max_chunk_size)

            self.load_files()

            markdown_chunker = MarkdownChunker(config, self.md_files)
            code_chunker = CodeChunker(config, self.py_files)

            markdown_chunker.prepare_documents()
            code_chunker.prepare_documents()

            self.documents = (
                markdown_chunker.documents + code_chunker.documents
            )

            #calculation statics for each doc
            for doc in self.documents:
                # tokenize the chunk ( pieces )
                if (doc.metadata["file_path"]).endswith(".md"):
                    pieces = self.tokenize_md_chunk(doc.page_content)
                elif (doc.metadata["file_path"]).endswith(".py"):
                    pieces = self.tokenize_py_chunk(doc.page_content)

                pieces = [piece.lower() for piece in pieces]

                # statics about each doc & terms frequency (TF)
                self.get_documents_statics(doc, pieces)

                #calculate document frequency (DF) 
                self.calculate_document_frequency(doc, pieces)

            # calcute inverse document frequency (IDF)
            for term in self.vocab_statics:
                self.calculate_inverse_df(term)

            # docs length and average 
            self.get_global_length_statics()

            # save indexed data To /data/processed
            self.save_data()

        except Exception as err:
            print(f"ERROR: {err}")
