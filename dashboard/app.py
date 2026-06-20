import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud, STOPWORDS
import matplotlib.pyplot as plt

# ── What is Streamlit? ────────────────────────────────────────────────────────
# Streamlit turns a normal Python script into a web app.
# Every st.something() call adds something to the page — a title,
# a chart, a table, a number. You don't write any HTML or CSS.
# ── What is Plotly? ───────────────────────────────────────────────────────────
# Plotly creates interactive charts. Hover over any chart in the browser
# and you can see the exact values. Much better than static images.
# pip install plotly streamlit
# streamlit run dashboard/app.py
# ─────────────────────────────────────────────────────────────────────────────

# ── Page setup ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Stream Chat Analyzer",
    layout="wide"
    # layout="wide" makes the dashboard use the full browser width
)

st.title("Stream Chat Analyzer")
st.caption("Channel: #oatley  |  Powered by VADER Sentiment Analysis")
# st.title() = big heading at the top
# st.caption() = small grey text underneath

st.divider()
# st.divider() draws a horizontal line to separate sections

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv("data/processed/chat_with_sentiment.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["minute"]    = pd.to_datetime(df["minute"])

per_minute_sentiment = pd.read_csv("data/processed/sentiment_per_minute.csv")
per_minute_sentiment["minute"] = pd.to_datetime(per_minute_sentiment["minute"])

# Calculate messages per minute (how busy was chat each minute?)
msgs_per_min = df.groupby("minute").size().reset_index(name="message_count")
# groupby("minute") → group all rows that share the same minute
# .size() → count how many rows are in each group
# reset_index(name="message_count") → turn it into a clean table with that column name

# Find the busiest minute
busiest = msgs_per_min.loc[msgs_per_min["message_count"].idxmax()]

# ── Section 1: Key Numbers (Metric Cards) ────────────────────────────────────
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)
# st.columns(4) splits the page into 4 equal columns side by side
# We assign each column to a variable so we can put things inside them

col1.metric("Total Messages",   len(df))
col2.metric("Unique Chatters",  df["username"].nunique())
col3.metric("Busiest Minute",   busiest["minute"].strftime("%H:%M"))
col4.metric("Messages (peak)",  int(busiest["message_count"]))
# st.metric() shows a big number with a label above it — like a KPI card
# .strftime("%H:%M") formats a datetime as "06:01" (hour:minute only)

st.divider()

# ── Section 2: Chat Volume Over Time ─────────────────────────────────────────
st.subheader("Chat Volume Over Time")
st.caption("How many messages were sent each minute during the stream?")

fig_volume = px.bar(
    msgs_per_min,
    x="minute",
    y="message_count",
    labels={"minute": "Time", "message_count": "Messages"},
    color="message_count",
    color_continuous_scale="Blues"
    # color_continuous_scale makes bars darker when the count is higher
    # so hype moments visually pop out
)
fig_volume.update_layout(coloraxis_showscale=False)
# hide the colour legend bar on the side — it's not needed here

st.plotly_chart(fig_volume, use_container_width=True)
# use_container_width=True makes the chart stretch to fill the full width

st.divider()

# ── Section 3: Sentiment Over Time ───────────────────────────────────────────
st.subheader("Sentiment Over Time")
st.caption("Average sentiment score per minute. Above 0 = positive chat, below 0 = negative.")

fig_sentiment = px.line(
    per_minute_sentiment,
    x="minute",
    y="avg_sentiment",
    labels={"minute": "Time", "avg_sentiment": "Avg Sentiment Score"},
    markers=True
    # markers=True adds a dot at each data point so you can hover over them
)
fig_sentiment.add_hline(
    y=0, line_dash="dash", line_color="gray"
)
# add_hline() draws a horizontal line at y=0 (the neutral point)
# line_dash="dash" makes it a dashed line so it's visually clear

st.plotly_chart(fig_sentiment, use_container_width=True)

st.divider()

# ── Section 4: Breakdown + Top Chatters (side by side) ───────────────────────
col_left, col_right = st.columns(2)

with col_left:
    # "with col_left:" means everything indented inside goes into the left column
    st.subheader("Sentiment Breakdown")

    breakdown = df["sentiment_label"].value_counts().reset_index()
    breakdown.columns = ["Sentiment", "Count"]
    # value_counts() counts Positive/Neutral/Negative
    # reset_index() turns the result into a normal 2-column table
    # We rename the columns to "Sentiment" and "Count" for the chart labels

    fig_pie = px.pie(
        breakdown,
        names="Sentiment",
        values="Count",
        color="Sentiment",
        color_discrete_map={
            "Positive": "#4CAF50",
            "Neutral":  "#9E9E9E",
            "Negative": "#F44336"
        }
        # color_discrete_map gives each slice a specific colour
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    st.subheader("Most Active Chatters")

    top_chatters = (
        df["username"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    top_chatters.columns = ["Username", "Messages"]

    fig_chatters = px.bar(
        top_chatters,
        x="Messages",
        y="Username",
        orientation="h"
        # orientation="h" makes it a horizontal bar chart
        # easier to read usernames on the left
    )
    fig_chatters.update_layout(yaxis={"categoryorder": "total ascending"})
    # categoryorder="total ascending" sorts bars so the most active chatter
    # is at the top

    st.plotly_chart(fig_chatters, use_container_width=True)

st.divider()

# ── Section 5: Most Positive and Negative Messages ───────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("Most Positive Messages")
    top_pos = df.nlargest(5, "sentiment_score")[["username", "message", "sentiment_score"]]
    top_pos.columns = ["User", "Message", "Score"]
    st.dataframe(top_pos, use_container_width=True, hide_index=True)
    # st.dataframe() shows a table that the user can scroll and sort

with col6:
    st.subheader("Most Negative Messages")
    top_neg = df.nsmallest(5, "sentiment_score")[["username", "message", "sentiment_score"]]
    top_neg.columns = ["User", "Message", "Score"]
    st.dataframe(top_neg, use_container_width=True, hide_index=True)

st.divider()

# ── Section 6: Word Cloud ─────────────────────────────────────────────────────
st.subheader("Most Used Words in Chat")
st.caption("Bigger = said more often. Filler words and the channel name are removed.")

# Step 1 — Join all messages into one giant block of text
all_text = " ".join(df["message"].astype(str).tolist())
# .tolist() turns the column into a plain Python list of strings
# " ".join() stitches them all together into one long string
# We need one string because WordCloud reads a block of text, not a list

# Step 2 — Build a set of words to ignore (stop words)
# STOPWORDS is a built-in list of common English words like "the", "a", "is"
# We add stream/channel-specific words that aren't real insights
custom_stops = STOPWORDS | {
    "oatley", "oatleyvibing", "oatleywave", "oatleyhype",
    "oatleygg", "oatleyhi", "oatleylol", "oatleypog",
    "oatleylove", "oatleywin", "oatleytrophy", "oatleybuild",
    "yo", "yeah", "yoo", "yooo", "yoooo", "yoooooo",
    "lol", "bro", "just", "like", "got", "get", "one",
    "im", "ur", "u", "r", "gonna", "gonna", "ws", "wsg"
}
# The | operator merges two sets together into one combined set

# Step 3 — Generate the word cloud
wc = WordCloud(
    width=1200,
    height=500,
    background_color="black",
    colormap="Blues",
    stopwords=custom_stops,
    max_words=80
    # max_words=80 → only show the 80 most common words so it stays readable
).generate(all_text)
# .generate(text) reads the text, counts word frequencies,
# and figures out how big to draw each word

# Step 4 — Draw it using matplotlib and display in Streamlit
fig_wc, ax = plt.subplots(figsize=(14, 5))
# plt.subplots() creates a blank figure (fig_wc) and an axes area (ax)
# figsize=(14, 5) sets the width and height in inches

ax.imshow(wc, interpolation="bilinear")
# ax.imshow() draws the word cloud image onto the axes
# interpolation="bilinear" makes the edges of text smoother

ax.axis("off")
# axis("off") hides the x/y axis lines and tick marks —
# we don't need them for an image

fig_wc.patch.set_facecolor("black")
# set_facecolor sets the background colour of the whole figure to black
# so it matches the word cloud background

st.pyplot(fig_wc)
# st.pyplot() takes a matplotlib figure and displays it in the Streamlit app
