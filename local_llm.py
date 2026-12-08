import torch
from llama_index.llms.huggingface import HuggingFaceLLM

llm = HuggingFaceLLM(
    model_name="Qwen/Qwen2.5-3B-Instruct",
    tokenizer_name="Qwen/Qwen2.5-3B-Instruct",
    context_window=4096,
    max_new_tokens=384,
    generate_kwargs={"do_sample": False, "temperature": 0.0, "repetition_penalty": 1.15, "do_sample": False},
    device_map="auto",
    model_kwargs={"torch_dtype": torch.float16},
)
