from llama_index.core import Settings
from llama_index.llms.huggingface import HuggingFaceLLM


def build_local_llm(
    model_name: str = "Qwen/Qwen2.5-7B-Instruct",
    temperature: float = 0.0,
    repetition_penalty: float = 1.15,
):
    llm = HuggingFaceLLM(
        model_name=model_name,
        tokenizer_name=model_name,
        generate_kwargs={
            "do_sample": False,
            "temperature": temperature,
            "repetition_penalty": repetition_penalty,
        },
    )
    if hasattr(llm, "temperature"):
        try:
            setattr(llm, "temperature", temperature)
        except Exception:
            pass
    Settings.llm = llm
    return llm
lm = build_local_llm()
