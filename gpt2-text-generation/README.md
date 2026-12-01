# GPT-2 Text Generation with Hugging Face Transformers

A small Python script that loads the pretrained GPT-2 language model and generates a text continuation from a user-provided prompt.

## Features
- Loads the pretrained GPT-2 model using the Transformers pipeline.
- Accepts a prompt from the command line.
- Generates a continuation using configurable generation length.
- Prints the generated text.

## Technology stack
Python, Hugging Face Transformers, GPT-2, PyTorch.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
python text_generation.py
```

The first run downloads the pretrained model, so an internet connection and sufficient disk space are needed.

## Scope
This project performs inference with a pretrained GPT-2 model. It does not train or fine-tune the model.
