import math
import re
from collections import defaultdict
from langchain_core.documents import Document


class BM25Scoring:

    def __init__(self, documents: list[Document]):
        self.documents: list[Document] = documents

        self.vocab_statics = {}
        self.documents_statics = []
        self.global_statics = {}


    def get_avg_doc_length(self):
        counter = 0

        for doc in self.documents_statics:
            counter += doc["document_length"]

        return round(counter/len(self.documents), 3)


    def get_term_frequency(self, pieces):
        tf_dict = defaultdict(int)

        for piece in pieces:
            tf_dict[piece] += 1

        return dict(tf_dict)


    def get_documents_statics(self, doc: Document, pieces: list[str]):
        self.documents_statics.append({
                "document": doc.page_content,
                "document_length": len(pieces),
                "TF_each_word": self.get_term_frequency(pieces)
            })


    def calculate_document_frequency(self, doc: Document, pieces: list[str]):
        for piece in set(pieces):
            self.vocab_statics.setdefault(piece, {"df": 0})["df"] += 1


    def calculate_inverse_df(self, term: str):
        term_df = self.vocab_statics[term]["df"]
        N = len(self.documents)
        fraction = 1 + (N - term_df + 0.5) / (term_df + 0.5)
        result = math.log(fraction)

        self.vocab_statics[term]["idf"] = round(result, 3)


    def get_global_length_statics(self):
        self.global_statics["total_number_of_docs"] = len(self.documents)
        self.global_statics["avg_docs_length"] = self.get_avg_doc_length()


    def tokenize(self, chunk: str) -> list[str]:
        return re.findall(r"\b[a-zA-Z0-9_'.]+\b", chunk.lower())


    def simulate(self):

        for doc in self.documents:

            # tokenize the chunk ( pieces )
            pieces = self.tokenize(doc.page_content)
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
        print(self.vocab_statics)
