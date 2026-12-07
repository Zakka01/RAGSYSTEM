import json, os
from src.indexing import IndexingPipeline
from src.searching import Searching
from src.searching import DatasetSearching
from src.answering import SingleQueryAnswer
from transformers import pipeline as llm_pipeline


class Pipeline:

    def __init__(self):
        self.indexed_data_file_path = "./data/processed/results_indexed_data.json"
        self.search_results_file_path = "./data/output/search_results/UnansweredQuestions"


    def get_indexed_data(self) -> dict:
        try:
            with open(self.indexed_data_file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"ERROR: Issue while fetching data from '{self.indexed_data_file_path}': {e}")
            exit(1)


    def get_search_results(self) -> dict:
        results = []
        try:
            for dir_path, dir_names, file_names in os.walk(self.search_results_file_path):
                for filename in file_names:
                    if filename.endswith(".json"):
                        filepath = os.path.join(dir_path, filename)
                        print(filepath)

                        with open(filepath, "r") as f:
                            data = json.load(f)
                            results.append(data)
            return results
        except Exception as e:
            print(f"ERROR: Issue while fetching search results - {e}")


    def load_llm(self) -> None:
        return llm_pipeline(
            "text-generation",
            model="Qwen/Qwen3-0.6B",
            device_map="auto",
        )


    def index(self, max_chunk_size: int = 2000):
        indexing = IndexingPipeline(max_chunk_size)
        indexing.simulate()


    def search(self, query: str, k: int = 5):
        index_data = self.get_indexed_data()
        searching = Searching(index_data, query, k)
        top_docs = searching.simulate()

        return top_docs


    def search_dataset(self, dataset_path: str, k: int, save_directory: str):
        index_data = self.get_indexed_data()
        searching = DatasetSearching(index_data, dataset_path, k, save_directory)
        searching.simulate()


    def answer(self, query: str, k: int = 5):
        llm_pipe = self.load_llm()
        search_results = self.search(query=query, k=k)
        answering = SingleQueryAnswer(query, k, llm_pipe, search_results)
        answering.generate_answer()


    def answer_dataset(self,
                       student_search_results_path: str, 
                       save_directory: str):
        pass