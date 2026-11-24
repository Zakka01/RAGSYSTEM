from src.indexing.pipeline import Pipeline


def index(max_chunk_size: int = 2000):

    # try :
        pipeline = Pipeline(max_chunk_size)
        pipeline.simulate()
    # except Exception as err:
        # print(f"ERROR: {err}")



