import fire
from src.pipeline import Pipeline

if __name__ == "__main__":
        fire.parser.DefaultParseValue = lambda value: value
        try:
                fire.Fire(Pipeline)
        except BaseException:
                print(f"ERROR: Check your CLI Arguments")