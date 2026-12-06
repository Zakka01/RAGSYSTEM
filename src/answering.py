
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


class Small_LLM_Model:

    def __init__(self, model_name="Qwen/Qwen3-0.6B"):
        self._tokenizer = AutoTokenizer.from_pretrained(model_name)

        if torch.backends.mps.is_available():
            device = "mps"
        elif torch.cuda.is_available():
            device = "cuda"
        else:
            device = "cpu"

        self._model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype="auto",
        ).to(device)

        self._model.eval()


    def encode(self, text):
        return self._tokenizer(text, return_tensors="pt").to(self._model.device)


    def decode(self, ids):
        return self._tokenizer.decode(ids, skip_special_tokens=True)


class AnswerGeneration:

    def __init__(self):
        self.llm = Small_LLM_Model()
