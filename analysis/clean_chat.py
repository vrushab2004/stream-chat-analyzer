import pandas as pd

# Step 1 — Load the CSV we created in parse_chat.py
df = pd.read_csv("data/processed/chat.csv")
# pd.read_csv() reads a CSV file and turns it into a DataFrame (table)
# At this point df has 3 columns: timestamp, username, message

print(f"Total messages loaded: {len(df)}")
# len(df) = number of rows in the table

# Step 2 — Convert timestamp back to a real datetime
# (When pandas reads a CSV, dates come back as plain text again)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Step 3 — Remove bot messages
BOTS = ["nightbot", "streamlabs", "heysidekick", "mamaremarkable"]
# These are accounts that are automated, not real viewers.
# heysidekick and mamaremarkable were spamming links in the chat.

df = df[~df["username"].isin(BOTS)]
# df["username"].isin(BOTS) → checks each row: is this username in our BOTS list?
#   returns True/False for every row
# The ~ at the front means "NOT" — so we KEEP rows where the answer is False
#   i.e. keep rows where the username is NOT a bot

print(f"Messages after removing bots: {len(df)}")

# Step 4 — Remove command messages (lines that start with !)
# Commands like "!duo", "!pc", "!sens" are just people asking the bot for info.
# They're not real conversation so we drop them too.
df = df[~df["message"].str.startswith("!")]
# df["message"].str.startswith("!") → True if message begins with "!"
# ~ flips it → we keep messages that do NOT start with "!"

print(f"Messages after removing commands: {len(df)}")

# Step 5 — Add a "minute" column
# We'll use this later to count messages per minute and spot hype spikes.
df["minute"] = df["timestamp"].dt.floor("min")
# dt.floor("min") rounds a timestamp DOWN to the nearest minute.
# So "06:01:37" becomes "06:01:00" and "06:01:59" also becomes "06:01:00"
# This lets us group all messages in the same minute together.

# Step 6 — Add a word count column
df["word_count"] = df["message"].str.split().str.len()
# str.split() splits the message into a list of words: "hello there" → ["hello", "there"]
# str.len() counts how many items are in that list → 2

# Step 7 — Reset the row numbers (index) so they start from 0 again
df = df.reset_index(drop=True)
# After filtering, the row numbers have gaps (e.g. 0, 3, 7, 10...).
# reset_index() renumbers them cleanly from 0, 1, 2, 3...
# drop=True means "throw away the old numbers, don't keep them as a column"

# Step 8 — Save the clean data
df.to_csv("data/processed/chat_clean.csv", index=False)

# Step 9 — Print a summary
print()
print("=== Clean Data Summary ===")
print(f"Rows: {len(df)}")
print(f"Time range: {df['timestamp'].min()}  →  {df['timestamp'].max()}")
print(f"Unique chatters: {df['username'].nunique()}")
# .nunique() = number of unique values (i.e. how many different people chatted)
print()
print("Top 10 most active chatters:")
print(df["username"].value_counts().head(10))
# value_counts() counts how many times each username appears
# .head(10) shows only the top 10
