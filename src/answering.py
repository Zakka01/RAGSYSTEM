import textwrap

class SingleQueryAnswer:

    def __init__(
        self,
        query: str,
        k: int,
        llm_pipe,
        search_results: list[dict]
    ):
        self.query = query
        self.k = k
        self.llm_pipe = llm_pipe
        self.search_results = search_results


    def get_chunks(self) -> list[dict]:
        sources = []
        for result in self.search_results:
            try:
                with open(result["file_path"], "r", encoding="utf-8") as f:
                    content = f.read()
            except (OSError, UnicodeDecodeError) as err:
                print(f"ERROR: {err}")
                continue
            sources.append({
                "file": result["file_path"],
                "text": content[result["first_character_index"]:
                                result["last_character_index"]],
            })
        return sources



    def build_prompt(self) -> str:
        sources = self.get_chunks()

        context = "\n\n".join(
            f"[Source {i} | file: {src['file']}]\n{src['text']}"
            for i, src in enumerate(sources, start=1)
        )

        print(context)

        NO_ANSWER = "I don't know based on the provided sources."
        SYSTEM = textwrap.dedent(f"""\
            You answer questions about the vLLM codebase.
            Use ONLY the code excerpts provided.
            Keep identifiers and values exactly as written.
            Never invent anything.
            If the excerpts do not contain the answer, reply exactly: {NO_ANSWER}
            Answer in 1 to 3 short sentences.""")


        messages = [
            {"role": "system", "content": SYSTEM},
            {"role": "user",
            "content": f"Code excerpts:\n{context}\n\nQuestion: {self.query}"},
        ]

        return self.llm_pipe.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False
        )



    def generate_answer(self, max_new_tokens: int = 256) -> str:

        if not self.query.strip():
            return "Please provide a question."

        if not self.search_results:
            return "I cannot determine this from the provided code."

        if max_new_tokens < 1:
            raise ValueError("max_new_tokens must be positive.")

        prompt = self.build_prompt()

        output = self.llm_pipe(
            prompt,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            return_full_text=False,
        )

        print("LLM Response: ", output[0]["generated_text"].strip())
        return output[0]["generated_text"].strip()
