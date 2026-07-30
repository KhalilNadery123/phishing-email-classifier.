# Phishing Email Classifier

This project helps you check emails and decide if they look like phishing emails or normal emails.

A phishing email is a fake or dangerous email that tries to trick someone.

This project can use one of these AI services:

- OpenAI
- Google AI
- Meta AI

You choose which one you want to use.

## What This Project Does

The project reads a spreadsheet-style file called a CSV file.

Each row in the file is one email.

The program sends each email to the AI service you choose. The AI answers with one of these two words:

- `phishing`
- `legitimate`

Then the program saves the answers into a new CSV file.

## Files In This Project

### `classify_emails.py`

This is the main program.

This is the file that checks the emails.

### `requirements.txt`

This tells Python what extra tools it needs to install.

### `.env.example`

This shows the names of the API keys.

Do not put real private keys on GitHub.

### `.gitignore`

This helps stop private files, datasets, and result files from being uploaded by mistake.

### `README.md`

This is the instruction file you are reading now.

## What You Need Before Starting

You need three things:

1. Python installed on your computer.
2. A CSV file of emails.
3. An API key for OpenAI, Google AI, or Meta AI.

You only need one API key if you only want to use one AI service.

## Your CSV File

The easiest file name to use is:

```bash
TREC_06.csv
```

Put this CSV file in the same folder as `classify_emails.py`.

The CSV should have these columns if possible:

- `sender`
- `receiver`
- `date`
- `subject`
- `body`
- `label`
- `urls`

The `label` column should use:

- `1` for phishing
- `0` for legitimate

If some columns are missing, the program tries to continue by using blank text.

## Step 1: Download The Project

On GitHub:

1. Click the green **Code** button.
2. Click **Download ZIP**.
3. Unzip the folder.
4. Open the folder on your computer.

## Step 2: Install The Needed Tools

Open a terminal in the project folder.

Then run:

```bash
pip install -r requirements.txt
```

This installs the Python tools the project needs.

## Step 3: Add Your API Key

An API key is like a password for an AI service.

Do not share it with other people.

Do not upload it to GitHub.

### If You Want To Use OpenAI

On Windows PowerShell, run:

```powershell
$env:OPENAI_API_KEY="paste_your_openai_api_key_here"
```

### If You Want To Use Google AI

On Windows PowerShell, run:

```powershell
$env:GEMINI_API_KEY="paste_your_google_ai_api_key_here"
```

### If You Want To Use Meta AI

On Windows PowerShell, run:

```powershell
$env:LLAMA_API_KEY="paste_your_meta_ai_api_key_here"
```

## Step 4: Test With Only 5 Emails First

This is very important.

AI services can cost money, so always test with a small number first.

### Test OpenAI

```bash
python classify_emails.py --provider openai --limit 5
```

### Test Google AI

```bash
python classify_emails.py --provider google_ai --limit 5
```

### Test Meta AI

```bash
python classify_emails.py --provider meta_ai --limit 5
```

If the test works, you can run more emails.

## Step 5: Run The Full CSV File

### Use OpenAI

```bash
python classify_emails.py --provider openai
```

### Use Google AI

```bash
python classify_emails.py --provider google_ai
```

### Use Meta AI

```bash
python classify_emails.py --provider meta_ai
```

## What File Gets Created

The program creates a results file.

Example results files:

```bash
phishing_predictions_openai.csv
phishing_predictions_google_ai.csv
phishing_predictions_meta_ai.csv
```

Open the results file to see what the AI predicted.

The results file includes:

- the row number
- the real answer from the dataset
- the AI answer
- the AI service used
- the model used
- the email subject

## Simple Examples

Use a different CSV file:

```bash
python classify_emails.py --csv my_emails.csv --provider openai
```

Only check 20 emails:

```bash
python classify_emails.py --provider google_ai --limit 20
```

Save the results with your own file name:

```bash
python classify_emails.py --provider meta_ai --output my_results.csv
```

## Important Parts Of The Code In Plain English

### Choosing The AI Service

```python
--provider openai
--provider google_ai
--provider meta_ai
```

This tells the program which AI service to use.

### API Keys

```python
OPENAI_API_KEY
GEMINI_API_KEY
LLAMA_API_KEY
```

These are private keys.

The program needs one of them so it can talk to the AI service.

### Reading The Email File

```python
load_emails(args.csv)
```

This opens your CSV file and prepares the email text.

### Turning Numbers Into Words

```python
1 = phishing
0 = legitimate
```

The dataset may use numbers.

The program changes the numbers into words so the result is easier to understand.

### Sending An Email To AI

```python
classify_email(...)
```

This sends one email to the AI service.

The AI decides if it is phishing or legitimate.

### Saving The Results

```python
to_csv(...)
```

This saves the answers into a CSV file.

The program saves after every email, so if something stops, you do not lose all progress.

### Showing The Score

At the end, the program prints scores like:

- Accuracy
- Precision
- Recall
- F1

In simple words, these scores show how well the AI did.

## Common Problems And Fixes

### Problem: `OPENAI_API_KEY is missing`

You chose OpenAI, but the OpenAI key is not set.

Set the OpenAI key and try again.

### Problem: `GEMINI_API_KEY is missing`

You chose Google AI, but the Google AI key is not set.

Set the Gemini/Google AI key and try again.

### Problem: `LLAMA_API_KEY is missing`

You chose Meta AI, but the Meta AI key is not set.

Set the Llama/Meta AI key and try again.

### Problem: `No such file or directory: TREC_06.csv`

The CSV file is missing or has a different name.

Put the CSV file in the project folder, or use:

```bash
python classify_emails.py --csv your_file_name.csv --provider openai
```

### Problem: It Is Taking Too Long

Large email files take time.

Try a smaller test:

```bash
python classify_emails.py --provider openai --limit 10
```

## Privacy Warning

This project sends email text to the AI service you choose.

Do not use private or sensitive emails unless you are allowed to send that data to that AI service.

## Cost Warning

AI services can cost money.

Always test with a small number first:

```bash
python classify_emails.py --provider openai --limit 5
```
