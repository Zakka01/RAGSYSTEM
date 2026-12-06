import json
from src.indexing import IndexingPipeline
from src.searching import Searching
from src.searching import DatasetSearching
from src.answering import AnswerGeneration


class Pipeline:

    def __init__(self):
        self.filepath = "./data/processed/results_indexed_data.json"


    def get_indexed_data(self) -> dict:
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"ERROR: Issue while fetching data from '{self.filepath}': {e}")
            exit(1)



    def index(self, max_chunk_size: int = 2000):
        indexing = IndexingPipeline(max_chunk_size)
        indexing.simulate()


    def search(self, query: str, k: int = 5):
        index_data = self.get_indexed_data()
        searching = Searching(index_data, query, k)
        top_docs = searching.simulate()

        i = 1
        for d in top_docs:
            print(f"TOP {i} \n {d}\n")
            i+=1


    def search_dataset(self, dataset_path: str, k: int, save_directory: str):
        index_data = self.get_indexed_data()
        searching = DatasetSearching(index_data, dataset_path, k, save_directory)
        searching.simulate()


    def answer(self, query: str, k: int = 5):
        answering = AnswerGeneration()