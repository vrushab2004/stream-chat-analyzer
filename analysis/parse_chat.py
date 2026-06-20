import re
import pandas as pd

# ── What is re? ───────────────────────────────────────────────────────────────
# re is Python's built-in regex library. Regex lets you describe a text
# pattern so Python can find and extract parts of a string.
# ── What is pandas? ───────────────────────────────────────────────────────────
# pandas is Python's main data library. Think of it like Excel in code.
# A "DataFrame" is just a table with rows and columns.

# Step 1 — Tell Python where the files are
INPUT_FILE = "data/raw/data.txt"       # the chat log you pasted
OUTPUT_FILE = "data/processed/chat.csv"  # the clean CSV we'll create

# Step 2 — This is the pattern that describes one line of our chat log:
# [2026-06-19 06:00:00] #oatley username: message
#
# Breaking down the pattern:
#   \[                →  match the literal [
#   (.+?)             →  capture anything inside the brackets (that's our timestamp)
#   \]                →  match the literal ]
#   \s#oatley\s       →  match " #oatley " (the channel name, we don't need it)
#   (\w+)             →  capture the username (letters, numbers, underscores)
#   :\s               →  match ": " after the username
#   (.+)              →  capture everything after that (the message)

PATTERN = r"\[(.+?)\] #oatley (\w+): (.+)"

# Step 3 — Open the file and loop through every line
rows = []  # this is an empty list — we'll add one row per message

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    # "with open" safely opens the file (and closes it when done)
    # "f" is just a nickname for the open file
    for line in f:
        # "for line in f" means: go through the file one line at a time
        line = line.strip()  # .strip() removes the newline character at the end

        match = re.match(PATTERN, line)
        # re.match() tries to match our PATTERN against the current line
        # If it matches, "match" holds the result. If not, match = None.

        if match:
            # Only do something if the line matched our pattern
            timestamp = match.group(1)  # group(1) = first thing in brackets = timestamp
            username  = match.group(2)  # group(2) = second capture = username
            message   = match.group(3)  # group(3) = third capture = message text

            rows.append({
                "timestamp": timestamp,
                "username":  username,
                "message":   message
            })
            # .append() adds a new dictionary (one row of data) to our list

# Step 4 — Turn the list of rows into a pandas DataFrame (a proper table)
df = pd.DataFrame(rows)
# pd.DataFrame(rows) converts our list of dicts into a table.
# Each dict becomes one row. The keys ("timestamp", "username", "message")
# become the column names.

# Step 5 — Convert the timestamp column from plain text into a real datetime
df["timestamp"] = pd.to_datetime(df["timestamp"])
# Right now "timestamp" is just a string like "2026-06-19 06:00:00".
# pd.to_datetime() tells pandas "this is actually a date/time value"
# so we can later do things like group by minute or find the busiest moment.

# Step 6 — Save the DataFrame as a CSV file
df.to_csv(OUTPUT_FILE, index=False)
# index=False means "don't write the row numbers as an extra column"

# Step 7 — Print a quick summary so we know it worked
print(f"Done! {len(df)} messages saved to {OUTPUT_FILE}")
print()
print("First 5 rows:")
print(df.head())  # .head() shows the first 5 rows of the table
print()
print("Column types:")
print(df.dtypes)  # .dtypes shows what type each column is
