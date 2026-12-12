import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM
)

from langchain_core.runnables import RunnableLambda


class LocalLLM:

    def __init__(
        self,
        model_name: str = "Qwen/Qwen2.5-0.5B-Instruct",
        max_new_tokens: int = 256
    ):
        self.model_name = model_name
        self.max_new_tokens = max_new_tokens

        self.device = (
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.dtype = (
            torch.float16
            if self.device == "cuda"
            else torch.float32
        )

        print(f"Loading LLM: {self.model_name}")
        print(f"LLM device: {self.device}")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=self.dtype
        ).to(self.device)

        self.model.eval()

        print("LLM loaded successfully")

    @torch.inference_mode()
    def generate(self, prompt_value) -> str:

        messages = []

        role_mapping = {
            "system": "system",
            "human": "user",
            "ai": "assistant"
        }

        for message in prompt_value.to_messages():

            messages.append({
                "role": role_mapping[message.type],
                "content": message.content
            })

        formatted_prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True
        )

        inputs = self.tokenizer(
            formatted_prompt,
            return_tensors="pt",
            add_special_tokens=False
        ).to(self.device)

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=self.max_new_tokens,
            do_sample=False
        )

        input_length = inputs["input_ids"].shape[1]

        generated_tokens = outputs[0][input_length:]

        response = self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens=True
        )

        return response.strip()

    def get_model(self):

        return RunnableLambda(self.generate)