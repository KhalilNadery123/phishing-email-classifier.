import argparse
import os
import time

import pandas as pd
from openai import OpenAI
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from tqdm import tqdm


LABEL_MAP = {
    "1": "phishing",
    "1.0": "phishing",
    "0": "legitimate",
    "0.0": "legitimate",
}


def check_api_key(client, model):
    """Make one tiny request so the user knows the API key works before the full run starts."""
    response = client.responses.create(model=model, input="Say only: working")
    print("OpenAI API test:", response.output_text)


def load_emails(csv_file):
    df = pd.read_csv(csv_file, engine="python", on_bad_lines="skip", encoding="utf-8")

    needed_columns = ["sender", "receiver", "date", "subject", "body", "label", "urls"]
    for column in needed_columns:
        if column in df.columns:
            df[column] = df[column].fillna("").astype(str)
        else:
            df[column] = ""

    df["true_label"] = df["label"].astype(str).str.strip().map(LABEL_MAP)
    df = df[df["true_label"].notna()].copy()

    df["text"] = (
        "Sender: " + df["sender"] + "\n"
        + "Receiver: " + df["receiver"] + "\n"
        + "Date: " + df["date"] + "\n"
        + "Subject: " + df["subject"] + "\n\n"
        + "Body: " + df["body"] + "\n\n"
        + "URLs: " + df["urls"]
    )

    df["text"] = df["text"].str.slice(0, 6000)
    return df


def classify_email(client, text, model):
    prompt = (
        "Classify the following email as phishing or legitimate.\n"
        "Return only one word: phishing or legitimate.\n\n"
        f"{text}"
    )

    response = client.responses.create(model=model, input=prompt, temperature=0)
    answer = response.output_text.strip().lower()

    if "phishing" in answer:
        return "phishing"
    if "legitimate" in answer:
        return "legitimate"
    return "unknown"


def print_scores(results):
    valid = results[
        results["label"].isin(["phishing", "legitimate"])
        & results["prediction"].isin(["phishing", "legitimate"])
    ].copy()

    if valid.empty:
        print("\nNo valid predictions to score.")
        return

    y_true = valid["label"].tolist()
    y_pred = valid["prediction"].tolist()

    print("\nAccuracy:", accuracy_score(y_true, y_pred))
    print("Precision:", precision_score(y_true, y_pred, pos_label="phishing", zero_division=0))
    print("Recall:", recall_score(y_true, y_pred, pos_label="phishing", zero_division=0))
    print("F1:", f1_score(y_true, y_pred, pos_label="phishing", zero_division=0))

    matrix = confusion_matrix(y_true, y_pred, labels=["phishing", "legitimate"])
    matrix_df = pd.DataFrame(
        matrix,
        index=["true_phishing", "true_legitimate"],
        columns=["pred_phishing", "pred_legitimate"],
    )

    print("\nConfusion matrix:")
    print(matrix_df)


def main():
    parser = argparse.ArgumentParser(description="Classify emails as phishing or legitimate.")
    parser.add_argument("--csv", default="TREC_06.csv", help="CSV file to read.")
    parser.add_argument("--output", default="phishing_predictions.csv", help="Where to save results.")
    parser.add_argument("--model", default="gpt-4.1-mini", help="OpenAI model to use.")
    parser.add_argument("--limit", type=int, default=None, help="Only test this many emails.")
    parser.add_argument("--pause", type=float, default=0.2, help="Seconds to wait after each email.")
    args = parser.parse_args()

    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is missing. Put your API key in your computer environment first.")

    client = OpenAI()
    check_api_key(client, args.model)

    emails = load_emails(args.csv)
    if args.limit:
        emails = emails.head(args.limit).copy()

    print("\nActual label counts:")
    print(emails["true_label"].value_counts())

    results = []
    for index, row in tqdm(emails.iterrows(), total=len(emails)):
        try:
            prediction = classify_email(client, row["text"], args.model)
        except Exception as error:
            prediction = f"error: {type(error).__name__}"

        results.append(
            {
                "index": index,
                "label": row["true_label"],
                "prediction": prediction,
                "subject": row["subject"],
            }
        )

        pd.DataFrame(results).to_csv(args.output, index=False)
        time.sleep(args.pause)

    results_df = pd.DataFrame(results)

    print("\nPredicted label counts:")
    print(results_df["prediction"].value_counts())

    print("\nActual label counts:")
    print(results_df["label"].value_counts())

    print_scores(results_df)
    print(f"\nSaved results to {args.output}")


if __name__ == "__main__":
    main()
