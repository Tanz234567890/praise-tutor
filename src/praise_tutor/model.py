"""Thin wrapper around a Hugging Face chat model (real inference).

torch/transformers are imported lazily so that unit tests can run without them.
Decoding is greedy (do_sample=False) so that every run is deterministic for a given
model, library version and device.
"""
from __future__ import annotations

import time

DEFAULT_MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
MAX_NEW_TOKENS = 220


class Tutor:
    def __init__(self, model_name: str = DEFAULT_MODEL, device: str | None = None, load_in_4bit: bool = False):
        """load_in_4bit: needed for 7B on a 16 GB Colab T4 (requires CUDA + bitsandbytes)."""
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_name = model_name + ("-4bit" if load_in_4bit else "")
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        if load_in_4bit:
            from transformers import BitsAndBytesConfig

            quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
            self.model = AutoModelForCausalLM.from_pretrained(model_name, quantization_config=quant, device_map="auto")
        else:
            self.model = AutoModelForCausalLM.from_pretrained(model_name, dtype=dtype)
            self.model.to(self.device)
        self.model.eval()
        self._torch = torch

    def generate(self, messages: list[dict], max_new_tokens: int = MAX_NEW_TOKENS) -> dict:
        """Return {'text', 'new_tokens', 'seconds'} for one chat completion."""
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        start = time.perf_counter()
        with self._torch.no_grad():
            out = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        new_ids = out[0, inputs["input_ids"].shape[1]:]
        return {
            "text": self.tokenizer.decode(new_ids, skip_special_tokens=True).strip(),
            "new_tokens": int(new_ids.shape[0]),
            "seconds": round(time.perf_counter() - start, 2),
        }
