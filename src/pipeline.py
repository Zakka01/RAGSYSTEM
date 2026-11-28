from src.indexing import IndexingPipeline
from src.searching import Searching
from src.searching import DatasetSearching


class Pipeline:

    def __init__(self):
        pass


    def index(self, max_chunk_size: int = 2000):
        indexing = IndexingPipeline(max_chunk_size)
        indexing.simulate()


    def search(self, query: str, k: int = 5):
        searching = Searching(query, k)
        top_docs = searching.simulate()

        i = 1
        for d in top_docs:
            print(f"TOP {i} \n {d}\n")
            i+=1


    def search_dataset(self, dataset_path: str, k: int, save_directory: str):
        searching = DatasetSearching(dataset_path, k, save_directory)
        searching.simulate()
