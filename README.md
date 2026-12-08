# 🔎 Multi-Agent Research Assistant

A multi-agent AI system that researches any topic end to end. Give it a topic and it searches the web, scrapes the best sources, writes a structured report, and then critiques its own work.

Think of it as a tiny newsroom: a **researcher** finds sources, a **reader** digs into the best ones, a **writer** drafts the story, and an **editor** scores it before it reaches you.

---

## How it works

```
Topic ──► Search Agent ──► Reader Agent ──► Writer Chain ──► Critic Chain ──► Report + Feedback
```

| Step | Component | What it does |
|------|-----------|--------------|
| 1 | **Search Agent** | Uses the Tavily-powered `web_search` tool to fetch titles, URLs and snippets |
| 2 | **Reader Agent** | Picks the 3 most relevant URLs and scrapes each with `scrape_url` |
| 3 | **Writer Chain** | Combines search results and scraped content into a structured report (Introduction, Key Findings, Conclusion, Sources) |
| 4 | **Critic Chain** | Reviews the report against the research and returns a score out of 10, strengths, areas to improve and a one-line verdict |

---

## Tech stack

- **Python 3.12+**
- **LangChain + LangGraph** for agents and LCEL chains
- **Google Gemini** (via `langchain-google-genai`) as the LLM
- **Tavily** for web search
- **BeautifulSoup + requests** for scraping page text
- **Streamlit** for the web interface
- **python-dotenv** for environment variables

---

## Project structure

```
MultiAgentSystem/
├── agents.py          # Search agent, reader agent, writer chain, critic chain
├── tools.py           # web_search (Tavily) and scrape_url (BeautifulSoup) tools
├── pipeline.py        # Runs the full pipeline in the terminal
├── app.py             # Streamlit web UI
├── requirements.txt   # Python dependencies
├── .env               # API keys (not committed to Git)
└── README.md
```

---

## Getting started

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd MultiAgentSystem
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS / WSL
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API keys

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

- Gemini key: [Google AI Studio](https://aistudio.google.com/)
- Tavily key: [tavily.com](https://tavily.com/)

> Never commit `.env` to Git. Add `.env` and `.venv/` to your `.gitignore`.

---

## Usage

### Option A: Streamlit web app

```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser, enter a topic and click **Run research**. Each agent's step shows live progress, and results appear in tabs:

- 📝 **Final Report**, with a download button for `.md`
- 🧐 **Critic Feedback**
- 🔍 **Search Results**
- 📄 **Scraped Content**

> Running on WSL? The message `gio: ... Operation not supported` is harmless. Streamlit just couldn't auto-open a browser, so open the link manually or run with `--server.headless true`.

### Option B: Command line

```bash
python pipeline.py
```

Enter a topic when prompted. Each step prints its output to the terminal.

---

## Limitations

- Scraped text is capped at 3,000 characters per page, and pages that block scrapers or render with JavaScript may return little or nothing.
- A run makes several LLM and web calls, so it can take a minute or more.
- Reports are only as good as the sources found, so check important claims against the original links.

---

## Roadmap

- [ ] Stream the agents' intermediate steps live in the UI
- [ ] Add a revise loop that rewrites the report using the critic's feedback
- [ ] Export the report as PDF or DOCX
- [ ] Save past research runs
- [ ] Let users choose how many sources to scrape

---

## License

Add your preferred license here (e.g. MIT).