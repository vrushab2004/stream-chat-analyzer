import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# ── What is VADER? ────────────────────────────────────────────────────────────
# VADER stands for Valence Aware Dictionary and sEntiment Reasoner.
# It's a tool built specifically for social media text — it understands
# things like ALL CAPS ("LETS GOOO"), repeated letters ("yoooooo"),
# and punctuation ("W!!!") which general sentiment tools miss.
# Each message gets a score from -1.0 (very negative) to +1.0 (very positive).
# pip install vaderSentiment
# ─────────────────────────────────────────────────────────────────────────────

pd.set_option("display.max_colwidth", 60)
# This tells pandas: when printing a table, show up to 60 characters
# per column instead of cutting them off with "..."

# Step 1 — Load the clean chat data
df = pd.read_csv("data/processed/chat_clean.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["minute"]    = pd.to_datetime(df["minute"])

print(f"Loaded {len(df)} messages")

# Step 2 — Create the VADER analyser (the tool that does the scoring)
analyser = SentimentIntensityAnalyzer()
# Think of this as turning on the sentiment scanner.
# We create it once and reuse it for every message.

# Step 3 — Score every message
def get_sentiment_score(text):
    # This function takes one message and returns its sentiment score.
    scores = analyser.polarity_scores(text)
    # polarity_scores() returns a dictionary like:
    # {"neg": 0.0, "neu": 0.5, "pos": 0.5, "compound": 0.6}
    #   neg      = how negative (0 to 1)
    #   neu      = how neutral  (0 to 1)
    #   pos      = how positive (0 to 1)
    #   compound = the overall score (-1.0 to +1.0) — this is the one we use
    return scores["compound"]

df["sentiment_score"] = df["message"].apply(get_sentiment_score)
# .apply() runs our function on every row in the "message" column
# and stores the result in a new column called "sentiment_score"

# Step 4 — Add a simple label: Positive / Neutral / Negative
def label_sentiment(score):
    # VADER's recommended thresholds:
    #   score >= 0.05  → Positive
    #   score <= -0.05 → Negative
    #   anything in between → Neutral
    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    else:
        return "Neutral"

df["sentiment_label"] = df["sentiment_score"].apply(label_sentiment)

# Step 5 — Print a breakdown of how many messages are in each category
print()
print("=== Sentiment Breakdown ===")
print(df["sentiment_label"].value_counts())
# value_counts() counts how many rows have each label

# Step 6 — Group by minute and calculate average sentiment per minute
# This tells us: at what point during the stream was chat most positive or negative?
per_minute = df.groupby("minute")["sentiment_score"].mean().reset_index()
# groupby("minute") → put all messages from the same minute into one group
# ["sentiment_score"].mean() → calculate the average score for each group
# .reset_index() → turn the result back into a clean table

per_minute.columns = ["minute", "avg_sentiment"]
# Rename the columns so they're clear

# Step 7 — Find the most positive and most negative moment
best_minute  = per_minute.loc[per_minute["avg_sentiment"].idxmax()]
worst_minute = per_minute.loc[per_minute["avg_sentiment"].idxmin()]
# .idxmax() → finds the row index where the value is highest
# .idxmin() → finds the row index where the value is lowest
# .loc[index] → retrieves that specific row

print()
print("=== Key Moments ===")
print(f"Most positive minute : {best_minute['minute']}  (score: {best_minute['avg_sentiment']:.2f})")
print(f"Most negative minute : {worst_minute['minute']}  (score: {worst_minute['avg_sentiment']:.2f})")
# :.2f means "show 2 decimal places"

# Step 8 — Show the 5 most positive and 5 most negative individual messages
print()
print("Top 5 most positive messages:")
print(df.nlargest(5, "sentiment_score")[["username", "message", "sentiment_score"]])
# nlargest(5, "sentiment_score") → gives us the 5 rows with the highest score
# [["username", "message", "sentiment_score"]] → only show these 3 columns

print()
print("Top 5 most negative messages:")
print(df.nsmallest(5, "sentiment_score")[["username", "message", "sentiment_score"]])

# Step 9 — Save both outputs
df.to_csv("data/processed/chat_with_sentiment.csv", index=False)
per_minute.to_csv("data/processed/sentiment_per_minute.csv", index=False)

print()
print("Saved: chat_with_sentiment.csv and sentiment_per_minute.csv")
