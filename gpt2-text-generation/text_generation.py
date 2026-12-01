from transformers import pipeline


def main():
    generator = pipeline("text-generation", model="gpt2")
    prompt = input("Enter a prompt: ").strip() or "My name is"

    results = generator(
        prompt,
        max_new_tokens=50,
        num_return_sequences=1,
        pad_token_id=50256,
    )

    print("\nGenerated text:")
    print(results[0]["generated_text"])


if __name__ == "__main__":
    main()
