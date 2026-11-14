import fire
from src.main.main import index

if __name__ == "__main__":
        fire.Fire({
        "index": index,
        # "search": search,
        # "search_dataset": search_dataset,
        # "answer": answer,
        # "answer_dataset": answer_dataset,
        # "evaluate": evaluate
    })