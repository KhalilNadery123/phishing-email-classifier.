# Phishing Email Classifier

This project reads a CSV file of emails and asks OpenAI to decide whether each email looks like:

- `phishing`
- `legitimate`

It saves the answers in a new CSV file and then prints simple scores, like accuracy and F1 score.

## What You Need

Before using this project, you need:

1. Python installed on your computer.
2. An OpenAI API key.
3. A CSV file named `TREC_06.csv`.

The CSV file should have these columns if possible:

- `sender`
- `receiver`
- `date`
- `subject`
- `body`
- `label`
- `urls`

The `label` column should use:

- `1` for phishing emails
- `0` for legitimate emails

## How To Use It

### 1. Download This Project

On GitHub, press the green **Code** button, then press **Download ZIP**.

Unzip the folder and open it on your computer.

### 2. Put Your CSV File In The Folder

Place your email CSV file inside this project folder.

The easiest name to use is:

```bash
TREC_06.csv
```

### 3. Install The Needed Python Packages

Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

This installs the helper tools the program needs.

### 4. Add Your OpenAI API Key

The program needs your OpenAI API key so it can ask OpenAI to classify the emails.

On Windows PowerShell, run:

```powershell
$env:OPENAI_API_KEY="paste_your_real_api_key_here"
```

On Mac or Linux, run:

```bash
export OPENAI_API_KEY="paste_your_real_api_key_here"
```

Do not share your API key publicly. Do not paste your real API key into GitHub.

### 5. Run A Small Test First

Start with only 5 emails:

```bash
python classify_emails.py --limit 5
```

This is cheaper and safer than running the whole file immediately.

### 6. Run The Full File

When the small test works, run:

```bash
python classify_emails.py
```

The program will create this file:

```bash
phishing_predictions.csv
```

That file contains the real label, the OpenAI prediction, and the email subject.

## Useful Options

Use a different CSV file:

```bash
python classify_emails.py --csv my_emails.csv
```

Save results with a different name:

```bash
python classify_emails.py --output my_results.csv
```

Only classify 20 emails:

```bash
python classify_emails.py --limit 20
```

Use a different model:

```bash
python classify_emails.py --model gpt-4.1-mini
```

## What The Files Mean

### `classify_emails.py`

This is the main program. It does all the work.

### `requirements.txt`

This lists the Python packages the project needs.

### `.gitignore`

This tells GitHub not to upload private or messy files, like your API key file, your CSV dataset, and prediction results.

### `.env.example`

This is an example file that shows where an API key would go. It is only an example. Do not put your real key in a public GitHub repo.

## Critical Parts Of The Code, Explained Simply

### 1. Connecting To OpenAI

```python
client = OpenAI()
```

This creates the connection to OpenAI.

The program expects your API key to be stored on your computer as `OPENAI_API_KEY`.

Think of the API key like a password. The code needs it, but it should not be posted online.

### 2. Checking The API Key

```python
check_api_key(client, args.model)
```

Before reading all the emails, the program sends one tiny test message to OpenAI.

If this fails, the program stops early. That way, you do not waste time trying to classify emails when the key is not working.

### 3. Reading The CSV File

```python
emails = load_emails(args.csv)
```

This opens the CSV file and prepares the email data.

It also fills in missing columns with blank text. That helps prevent the program from crashing if one column is missing.

### 4. Changing `1` And `0` Into Words

```python
LABEL_MAP = {
    "1": "phishing",
    "1.0": "phishing",
    "0": "legitimate",
    "0.0": "legitimate",
}
```

Many datasets use numbers instead of words.

This project changes:

- `1` into `phishing`
- `0` into `legitimate`

That makes the results easier to read.

### 5. Building One Email Message

```python
df["text"] = (
    "Sender: " + df["sender"] + "\n"
    + "Receiver: " + df["receiver"] + "\n"
    + "Date: " + df["date"] + "\n"
    + "Subject: " + df["subject"] + "\n\n"
    + "Body: " + df["body"] + "\n\n"
    + "URLs: " + df["urls"]
)
```

This combines the sender, receiver, subject, body, and URLs into one block of text.

That block is what OpenAI reads.

### 6. Asking OpenAI To Classify One Email

```python
prediction = classify_email(client, row["text"], args.model)
```

This sends one email to OpenAI and asks:

Is this email phishing or legitimate?

The program tells OpenAI to answer with only one word.

### 7. Saving Progress After Every Email

```python
pd.DataFrame(results).to_csv(args.output, index=False)
```

This saves the results after every email.

This is important because the full dataset can take a long time. If the program stops halfway, you still keep the work that was already finished.

### 8. Waiting A Little Between Emails

```python
time.sleep(args.pause)
```

This makes the program wait a tiny bit after each email.

That helps reduce API rate-limit problems.

### 9. Measuring Accuracy

```python
print_scores(results_df)
```

This compares the real answers from the dataset with OpenAI's predictions.

It prints:

- Accuracy: how often the prediction was correct.
- Precision: when it says phishing, how often it is right.
- Recall: how many real phishing emails it found.
- F1: a combined score for precision and recall.

## Important Warning About Cost

Every email sent to OpenAI may cost money.

That is why you should test with:

```bash
python classify_emails.py --limit 5
```

before running the full dataset.

## Common Problems

### `OPENAI_API_KEY is missing`

Your API key is not set.

Set it again using the command in the API key section above.

### `No such file or directory: TREC_06.csv`

The CSV file is not in the project folder, or it has a different name.

Move the file into the folder or run:

```bash
python classify_emails.py --csv your_file_name.csv
```

### The Program Is Taking A Long Time

That is normal for a large email dataset.

Try a smaller test:

```bash
python classify_emails.py --limit 10
```

## Privacy Note

This project sends email text to OpenAI for classification.

Do not use private, sensitive, or confidential emails unless you are allowed to send that data to OpenAI.
