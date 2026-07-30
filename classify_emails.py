import argparse
import os
import time

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from tqdm import tqdm


# GUIDE: The dataset uses numbers for the real answer.
# 1 means the email is phishing. 0 means the email is legitimate.
# This map changes those numbers into simple words that are easier to read.
LABEL_MAP = {
    "1": "phishing",
    "1.0": "phishing",
    "0": "legitimate",
    "0.0": "legitimate",
}

# GUIDE: This is where the program stores the three AI choices.
# The user chooses one provider with --provider openai, --provider google_ai, or --provider meta_ai.
# Each provider has its own API key name and default model.
PROVIDERS = {
    "openai": {
        "api_key": "OPENAI_API_KEY",
        "default_model": "gpt-4.1-mini",
        "name": "OpenAI",
    },
    "google_ai": {
        "api_key": "GEMINI_API_KEY",
        "default_model": "gemini-1.5-flash",
        "name": "Google AI",
    },
    "meta_ai": {
        "api_key": "LLAMA_API_KEY",
        "default_model": "Llama-3.3-8B-Instruct",
        "name": "Meta AI / Llama",
    },
}


def get_api_key(provider):
    # GUIDE: An API key is like a private password for the AI service.
    # The program looks for the key on your computer, not inside this file.
    # This is safer because private keys should not be uploaded to GitHub.
    key_name = PROVIDERS[provider]["api_key"]
    api_key = os.environ.get(key_name)
    if not api_key:
        raise RuntimeError(f"{key_name} is missing. Set this API key before running the program.")
    return api_key


def create_client(provider):
    # GUIDE: A client is the connection to the AI service.
    # This function creates the right connection depending on the provider the user chose.
    api_key = get_api_key(provider)

    if provider == "openai":
        from openai import OpenAI

        return OpenAI(api_key=api_key)

    if provider == "google_ai":
        from google import genai

        return genai.Client(api_key=api_key)

    if provider == "meta_ai":
        from llama_api_client import LlamaAPIClient

        return LlamaAPIClient(api_key=api_key)

    raise ValueError(f"Unknown provider: {provider}")


def get_meta_text(response):
    # GUIDE: Different AI tools return answers in slightly different shapes.
    # This helper extracts the text answer from Meta AI / Llama responses.
    message = getattr(response, "completion_message", "")

    if isinstance(message, str):
        return message

    content = getattr(message, "content", None)
    if isinstance(content, str):
        return content

    text = getattr(message, "text", None)
    if isinstance(text, str):
        return text

    if hasattr(message, "to_dict"):
        return str(message.to_dict())

    return str(message)


def ask_llm(client, provider, model, prompt):
    # GUIDE: This function sends the question to the selected AI service.
    # The rest of the program can call this one function without worrying about provider details.
    if provider == "openai":
        response = client.responses.create(model=model, input=prompt, temperature=0)
        return response.output_text

    if provider == "google_ai":
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config={"temperature": 0},
        )
        return response.text or ""

    if provider == "meta_ai":
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        return get_meta_text(response)

    raise ValueError(f"Unknown provider: {provider}")


def check_api_key(client, provider, model):
    # GUIDE: This does a tiny test before checking all emails.
    # If the API key is wrong, the program stops early instead of wasting time.
    response = ask_llm(client, provider, model, "Say only: working")
    print(f"{PROVIDERS[provider]['name']} API test:", response.strip())


def load_emails(csv_file):
    # GUIDE: This opens the CSV file. A CSV is like a simple spreadsheet file.
    # on_bad_lines="skip" means broken rows are skipped instead of crashing the program.
    df = pd.read_csv(csv_file, engine="python", on_bad_lines="skip", encoding="utf-8")

    # GUIDE: These are the columns the program expects.
    # If a column is missing, the program creates it as blank so it can keep going.
    needed_columns = ["sender", "receiver", "date", "subject", "body", "label", "urls"]
    for column in needed_columns:
        if column in df.columns:
            df[column] = df[column].fillna("").astype(str)
        else:
            df[column] = ""

    # GUIDE: Change the real answer from 1/0 into phishing/legitimate.
    # Rows with labels that are not 1 or 0 are removed because they cannot be scored.
    df["true_label"] = df["label"].astype(str).str.strip().map(LABEL_MAP)
    df = df[df["true_label"].notna()].copy()

    # GUIDE: The AI reads one block of text for each email.
    # This joins the sender, receiver, date, subject, body, and URLs together.
    df["text"] = (
        "Sender: " + df["sender"] + "\n"
        + "Receiver: " + df["receiver"] + "\n"
        + "Date: " + df["date"] + "\n"
        + "Subject: " + df["subject"] + "\n\n"
        + "Body: " + df["body"] + "\n\n"
        + "URLs: " + df["urls"]
    )

    # GUIDE: Very long emails can cost more money and take longer.
    # This keeps only the first 6000 characters of each email.
    df["text"] = df["text"].str.slice(0, 6000)
    return df


def classify_email(client, provider, model, text):
    # GUIDE: This is the instruction sent to the AI.
    # It asks for only one word so the result is easy to save and score.
    prompt = (
        "Classify the following email as phishing or legitimate.\n"
        "Return only one word: phishing or legitimate.\n\n"
        f"{text}"
    )

    answer = ask_llm(client, provider, model, prompt).strip().lower()

    # GUIDE: Sometimes the AI may reply with extra words.
    # These checks still pick the correct label if the important word is present.
    if "phishing" in answer:
        return "phishing"
    if "legitimate" in answer:
        return "legitimate"
    return "unknown"


def print_scores(results):
    # GUIDE: Only normal answers can be scored.
    # Errors and unknown answers are not included in the final score.
    valid = results[
        results["label"].isin(["phishing", "legitimate"])
        & results["prediction"].isin(["phishing", "legitimate"])
    ].copy()

    if valid.empty:
        print("\nNo valid predictions to score.")
        return

    y_true = valid["label"].tolist()
    y_pred = valid["prediction"].tolist()

    # GUIDE: These numbers explain how well the AI performed.
    # Accuracy means how often it was correct overall.
    # Precision, recall, and F1 focus especially on phishing detection.
    print("\nAccuracy:", accuracy_score(y_true, y_pred))
    print("Precision:", precision_score(y_true, y_pred, pos_label="phishing", zero_division=0))
    print("Recall:", recall_score(y_true, y_pred, pos_label="phishing", zero_division=0))
    print("F1:", f1_score(y_true, y_pred, pos_label="phishing", zero_division=0))

    # GUIDE: The confusion matrix shows mistakes in a table.
    # For example, it can show phishing emails that were wrongly called legitimate.
    matrix = confusion_matrix(y_true, y_pred, labels=["phishing", "legitimate"])
    matrix_df = pd.DataFrame(
        matrix,
        index=["true_phishing", "true_legitimate"],
        columns=["pred_phishing", "pred_legitimate"],
    )

    print("\nConfusion matrix:")
    print(matrix_df)


def main():
    # GUIDE: These are command-line options.
    # They let the user choose the CSV file, AI provider, model, and test size.
    parser = argparse.ArgumentParser(description="Classify emails as phishing or legitimate with OpenAI, Google AI, or Meta AI.")
    parser.add_argument("--csv", default="TREC_06.csv", help="CSV file to read.")
    parser.add_argument("--output", default=None, help="Where to save results.")
    parser.add_argument("--provider", choices=PROVIDERS.keys(), default="openai", help="AI provider to use.")
    parser.add_argument("--model", default=None, help="Model to use. If empty, the provider default is used.")
    parser.add_argument("--limit", type=int, default=None, help="Only test this many emails.")
    parser.add_argument("--pause", type=float, default=0.2, help="Seconds to wait after each email.")
    args = parser.parse_args()

    # GUIDE: If the user does not choose a model, use the default model for that provider.
    model = args.model or PROVIDERS[args.provider]["default_model"]
    output_file = args.output or f"phishing_predictions_{args.provider}.csv"

    client = create_client(args.provider)
    check_api_key(client, args.provider, model)

    emails = load_emails(args.csv)
    if args.limit:
        emails = emails.head(args.limit).copy()

    print("\nProvider:", PROVIDERS[args.provider]["name"])
    print("Model:", model)

    print("\nActual label counts:")
    print(emails["true_label"].value_counts())

    results = []
    for index, row in tqdm(emails.iterrows(), total=len(emails)):
        try:
            prediction = classify_email(client, args.provider, model, row["text"])
        except Exception as error:
            prediction = f"error: {type(error).__name__}"

        results.append(
            {
                "index": index,
                "label": row["true_label"],
                "prediction": prediction,
                "provider": args.provider,
                "model": model,
                "subject": row["subject"],
            }
        )

        # GUIDE: Save after every email, not only at the end.
        # If the program stops halfway, the completed work is still saved.
        pd.DataFrame(results).to_csv(output_file, index=False)

        # GUIDE: A short pause helps avoid sending requests too quickly.
        time.sleep(args.pause)

    results_df = pd.DataFrame(results)

    print("\nPredicted label counts:")
    print(results_df["prediction"].value_counts())

    print("\nActual label counts:")
    print(results_df["label"].value_counts())

    print_scores(results_df)
    print(f"\nSaved results to {output_file}")


if __name__ == "__main__":
    main()
