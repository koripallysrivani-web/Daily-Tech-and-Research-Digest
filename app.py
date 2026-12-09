"""
Daily Tech and Research Digest  |  Batch B-105  |  AI & Productivity
A personal news desk for developers and students, built with Streamlit.

Run:   pip install streamlit
       streamlit run app.py
"""
import json
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Dev Desk", page_icon="📰", layout="wide")

STORE = Path("desk_data.json")  # saved stories, read marks and your own links
TOPICS = ["AI", "Productivity", "Web", "Security", "Open source",
          "Careers", "Study skills", "Research"]
AUDIENCES = ["Everyone", "Developers", "Students"]

# Starter stories. Add your own in the "Add story" tab.
SAMPLE = [
    {"id": "s1", "title": "Prompting a coding assistant: what to include",
     "summary": "Context, constraints and a failing test beat a long wish list.",
     "topic": "AI", "audience": "Everyone", "mins": 7},
    {"id": "s2", "title": "Evaluating AI-generated code before you merge it",
     "summary": "Reproduce, read, test edge cases and check every new dependency.",
     "topic": "AI", "audience": "Developers", "mins": 8},
    {"id": "s3", "title": "A weekly review that keeps your task list honest",
     "summary": "Fifteen minutes on Friday to close, drop or reschedule every task.",
     "topic": "Productivity", "audience": "Everyone", "mins": 5},
    {"id": "s4", "title": "Using AI tools to study without copying answers",
     "summary": "Ask for hints and explanations, then rewrite the solution yourself.",
     "topic": "Productivity", "audience": "Students", "mins": 6},
    {"id": "s5", "title": "How to read a research paper in 30 minutes",
     "summary": "Abstract, figures, conclusion first, then the method if it matters.",
     "topic": "Research", "audience": "Students", "mins": 8},
    {"id": "s6", "title": "Turning a paper into a small working demo",
     "summary": "Pick one claim, reproduce it on toy data and note what differs.",
     "topic": "Research", "audience": "Developers", "mins": 12},
    {"id": "s7", "title": "How HTTP caching decides what to reuse",
     "summary": "Cache-Control, ETag and validation, with one request repeated.",
     "topic": "Web", "audience": "Developers", "mins": 9},
    {"id": "s8", "title": "Threat modeling in one afternoon",
     "summary": "Draw the data flow, list what an attacker wants, rank the fixes.",
     "topic": "Security", "audience": "Developers", "mins": 12},
    {"id": "s9", "title": "Finding your first open source issue",
     "summary": "Read the contributing guide and pick a good first issue.",
     "topic": "Open source", "audience": "Students", "mins": 8},
    {"id": "s10", "title": "A portfolio that answers a recruiter's questions",
     "summary": "Three projects, one page each: the problem, your part, a link.",
     "topic": "Careers", "audience": "Students", "mins": 7},
    {"id": "s11", "title": "An 8-week plan for data structures",
     "summary": "One topic a week, two practice sets and a Sunday review.",
     "topic": "Study skills", "audience": "Students", "mins": 10},
    {"id": "s12", "title": "Keeping a dev journal you will reread",
     "summary": "Three lines a day: what you tried, what broke, what is next.",
     "topic": "Productivity", "audience": "Developers", "mins": 4},
]

FEEDS = {
    "Hacker News front page": "https://hnrss.org/frontpage",
    "arXiv: Artificial Intelligence": "https://rss.arxiv.org/rss/cs.AI",
    "arXiv: Software Engineering": "https://rss.arxiv.org/rss/cs.SE",
}


# ---------- data helpers ----------
def load_data():
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"saved": [], "read": [], "mine": []}


def save_data():
    try:
        STORE.write_text(json.dumps(st.session_state.data), encoding="utf-8")
    except OSError:
        st.warning("Could not write desk_data.json, changes last for this session only.")


def toggle(key, story_id):
    items = st.session_state.data[key]
    if story_id in items:
        items.remove(story_id)
    else:
        items.append(story_id)
    save_data()


def delete_story(story_id):
    d = st.session_state.data
    d["mine"] = [s for s in d["mine"] if s["id"] != story_id]
    for key in ("saved", "read"):
        if story_id in d[key]:
            d[key].remove(story_id)
    save_data()


def all_stories():
    return st.session_state.data["mine"] + SAMPLE


@st.cache_data(ttl=3600, show_spinner="Fetching feed...")
def fetch_feed(url, limit=10):
    req = urllib.request.Request(url, headers={"User-Agent": "DevDesk/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        root = ET.fromstring(resp.read())
    items = []
    for node in root.iter("item"):
        items.append({"title": (node.findtext("title") or "").strip(),
                      "link": (node.findtext("link") or "").strip()})
        if len(items) >= limit:
            break
    return items


# ---------- UI pieces ----------
def story_card(story, prefix):
    d = st.session_state.data
    sid = story["id"]
    is_saved, is_read = sid in d["saved"], sid in d["read"]
    with st.container(border=True):
        title = story["title"]
        if story.get("link"):
            title = f"[{title}]({story['link']})"
        st.markdown(f"**{'~~' + title + '~~' if is_read else title}**")
        origin = "Added by you" if story.get("link") else "Sample"
        st.caption(f"{story['topic']}, {story['mins']} min read, {origin}")
        if story.get("summary"):
            st.write(story["summary"])
        c1, c2, c3, _ = st.columns([1.2, 1.2, 1, 3])
        c1.button("Saved" if is_saved else "Save to desk", key=f"{prefix}save{sid}",
                  type="primary" if is_saved else "secondary",
                  on_click=toggle, args=("saved", sid))
        c2.button("Mark unread" if is_read else "Mark read", key=f"{prefix}read{sid}",
                  on_click=toggle, args=("read", sid))
        if story.get("link"):
            c3.button("Remove", key=f"{prefix}del{sid}",
                      on_click=delete_story, args=(sid,))


# ---------- app ----------
if "data" not in st.session_state:
    st.session_state.data = load_data()

st.title("Dev Desk")
st.caption(f"Daily Tech and Research Digest  |  Batch B-105  |  AI & Productivity  |  "
           f"{date.today():%A, %d %B %Y}")

with st.sidebar:
    st.header("Filters")
    audience = st.radio("Audience", AUDIENCES)
    topics = st.multiselect("Topics", TOPICS, placeholder="All topics")
    query = st.text_input("Search", placeholder="Search stories")
    max_mins = st.slider("Longest read (minutes)", 3, 20, 20)
    sort_by = st.selectbox("Sort by", ["Newest added first", "Shortest read", "Title A to Z"])

stories = all_stories()


def matches(s):
    topic_ok = not topics or s["topic"] in topics
    audience_ok = audience == "Everyone" or s["audience"] in (audience, "Everyone")
    text = f"{s['title']} {s.get('summary', '')}".lower()
    return topic_ok and audience_ok and s["mins"] <= max_mins and query.lower() in text


filtered = [s for s in stories if matches(s)]
if sort_by == "Shortest read":
    filtered.sort(key=lambda s: s["mins"])
elif sort_by == "Title A to Z":
    filtered.sort(key=lambda s: s["title"].lower())

d = st.session_state.data
tab_digest, tab_desk, tab_live, tab_add = st.tabs(
    ["Today's digest", "My desk", "Live feeds", "Add story"])

with tab_digest:
    pick = SAMPLE[date.today().toordinal() % len(SAMPLE)]
    st.info(f"Pick of the day: **{pick['title']}** ({pick['topic']}, {pick['mins']} min)")
    st.write(f"{len(filtered)} stories match your filters.")
    if not filtered:
        st.write("No stories match. Clear the search or widen the filters in the sidebar.")
    for story in filtered:
        story_card(story, "d")

with tab_desk:
    saved = [s for s in stories if s["id"] in d["saved"]]
    unread = [s for s in saved if s["id"] not in d["read"]]
    m1, m2, m3 = st.columns(3)
    m1.metric("Saved", len(saved))
    m2.metric("Unread", len(unread))
    m3.metric("Minutes left", sum(s["mins"] for s in unread))
    if saved:
        st.progress((len(saved) - len(unread)) / len(saved), text="Reading progress")
        for story in saved:
            story_card(story, "k")
    else:
        st.write("Nothing saved yet. Use Save to desk in the digest to start your reading list.")

with tab_live:
    st.write("Fetch today's headlines from public feeds. This needs an internet connection.")
    source = st.selectbox("Source", list(FEEDS))
    if st.button("Load headlines"):
        try:
            for item in fetch_feed(FEEDS[source]):
                st.markdown(f"- [{item['title']}]({item['link']})")
        except Exception as err:  # network down, feed changed, timeout
            st.error(f"Could not load this feed ({err}). Check your connection and try again.")

with tab_add:
    with st.form("add_story", clear_on_submit=True):
        new_title = st.text_input("Title")
        new_link = st.text_input("Link (https://...)")
        c1, c2, c3 = st.columns(3)
        new_topic = c1.selectbox("Topic", TOPICS)
        new_aud = c2.selectbox("Audience", AUDIENCES)
        new_mins = c3.number_input("Minutes to read", 1, 60, 5)
        if st.form_submit_button("Add to feed"):
            if not new_title.strip() or not new_link.startswith(("http://", "https://")):
                st.error("Enter a title and a link that starts with http:// or https://")
            else:
                d["mine"].insert(0, {"id": f"m{len(d['mine'])}{int(date.today().toordinal())}{abs(hash(new_title)) % 10000}",
                                     "title": new_title.strip(), "summary": "",
                                     "link": new_link.strip(), "topic": new_topic,
                                     "audience": new_aud, "mins": int(new_mins)})
                save_data()
                st.success("Added. Find it in Today's digest.")
