# Stream Chat Analyzer

A data analytics dashboard that turns raw Twitch chat logs into actionable insights for streamers — built with Python, pandas, VADER sentiment analysis, and Streamlit.

---

## What It Does

Streamers get thousands of chat messages during a live session but have no way to understand them at scale. This tool processes a full chat log and answers:

- **When** was chat most active? (hype detection)
- **How** did viewer sentiment shift across the stream?
- **What** topics and words dominated the conversation?
- **Who** were the most engaged viewers?

---

## Data Source

### Step 1 — Find the live stream

The data was collected from **Oatley's** Twitch channel during the Reload Elite Series Play-Ins on June 19, 2026.

![Oatley Twitch Stream](images/Screenshot%202026-06-19%20162641.png)

---

### Step 2 — Extract the chat log

Using the **Twitch Logs** tool, the full chat history for the `#oatley` channel was retrieved and copied as a `.txt` file.

![Twitch Logs Site](images/Screenshot%202026-06-20%20125306.png)

---

### Step 3 — Raw data format

Each line follows a consistent structure that Python parses with regex:

```
[YYYY-MM-DD HH:MM:SS] #oatley username: message
```

![Raw Chat Log](images/Screenshot%202026-06-20%20125325.png)

---

## Dashboard Features

| Feature | Description |
|---|---|
| **KPI Cards** | Total messages, unique chatters, busiest minute, peak message count |
| **Chat Volume Over Time** | Bar chart showing messages per minute — reveals hype spikes |
| **Sentiment Over Time** | Line chart of average sentiment per minute across the stream |
| **Sentiment Breakdown** | Pie chart splitting chat into Positive / Neutral / Negative |
| **Most Active Chatters** | Horizontal bar chart of the top 10 most engaged viewers |
| **Top Messages** | Tables showing the most positive and most negative messages |
| **Word Cloud** | Most frequently used words — filler words and bots removed |

---

## How It Works

```
data/raw/data.txt
       │
       ▼
analysis/parse_chat.py       → extracts timestamp, username, message into CSV
       │
       ▼
analysis/clean_chat.py       → removes bots, bot commands, adds minute column
       │
       ▼
analysis/sentiment.py        → scores each message with VADER (-1.0 to +1.0)
       │
       ▼
dashboard/app.py             → Streamlit dashboard visualising everything
```

---

## Tech Stack

| Tool | Purpose |
|---|---|
| **Python** | Core language |
| **pandas** | Data loading, cleaning, grouping |
| **VADER** | Sentiment analysis built for social media text |
| **Streamlit** | Interactive web dashboard |
| **Plotly** | Interactive charts |
| **WordCloud** | Word frequency visualisation |
| **Regex (re)** | Parsing raw chat log format |

---

## Setup & Run

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Add your chat log**

Drop a Twitch chat log `.txt` file into `data/raw/data.txt`

**3. Run the pipeline**
```bash
python analysis/parse_chat.py
python analysis/clean_chat.py
python analysis/sentiment.py
```

**4. Launch the dashboard**
```bash
streamlit run dashboard/app.py
```

---

## Project Structure

```
stream-chat-analyzer/
├── data/
│   ├── raw/               ← raw chat log (.txt)
│   └── processed/         ← cleaned CSVs (auto-generated)
├── analysis/
│   ├── parse_chat.py      ← step 1: parse raw log into CSV
│   ├── clean_chat.py      ← step 2: remove bots, add columns
│   └── sentiment.py       ← step 3: score sentiment per message
├── dashboard/
│   └── app.py             ← Streamlit dashboard
├── images/                ← screenshots documenting data source
├── requirements.txt
└── README.md
```

---

## Context

Built as a portfolio project targeting **Challenge 2 (Chat Insights Engine)** of the Easygo Mini Hackathon — focused on turning live stream chat into actionable insights for streamers and viewers.
