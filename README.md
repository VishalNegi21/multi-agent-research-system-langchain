# Multi Agent LangChain Research Platform

A modern, open-source research assistant built with Python, Streamlit, and LangChain. This project demonstrates a multi-agent workflow that can search the web, scrape relevant sources, generate a structured research report, and provide a critique of the output.

It is designed as a simple but practical example of how multiple specialized agents can work together to solve a research task.

## Why this project?

- Combines search, extraction, writing, and review into a single workflow
- Uses a conversational web UI for easy interaction
- Shows how LangChain agents can be orchestrated for real-world research tasks
- Easy to extend with more agents, tools, or LLM providers

## Features

- 🔎 Search Agent: finds relevant and reliable web sources
- 🌐 Reader Agent: scrapes and extracts useful content from selected pages
- ✍️ Writer Chain: turns raw research into a polished report
- 🧐 Critic Chain: reviews the report for clarity, completeness, and quality
- 📥 Report download: export the generated report as Markdown
- 🖥️ Streamlit UI: run the experience from your browser with minimal setup

## Tech Stack

- Python 3.11+
- Streamlit
- LangChain
- Google Gemini
- Tavily Search API
- BeautifulSoup, trafilatura, readability-lxml

## Project Structure

```text
.
├── app.py                  # Streamlit application entry point
├── main.py                 # Simple script entry point for pipeline testing
├── pyproject.toml          # Project metadata and dependencies
├── requirements.txt        # Installable dependencies
├── src/
│   ├── agents/
│   │   └── agents.py       # Agent and chain definitions
│   ├── pipelines/
│   │   └── pipelines.py    # Research pipeline orchestration
│   └── tools/
│       └── tools.py        # Web search and scraping tools
```

## Getting Started

### Prerequisites

Before running the project, make sure you have:

- Python 3.11 or newer
- A Google AI API key for Gemini
- A Tavily API key for search

### Installation

Clone the repository and install the dependencies:

```bash
git clone <your-repo-url>
cd multi-agent-langchain
python -m venv .venv
source .venv/bin/activate   # On macOS/Linux
.\.venv\Scripts\Activate.ps1  # On Windows PowerShell
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root with the following values:

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
```

## Running the App

Start the Streamlit application:

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal and enter a research topic.

## How It Works

1. The Search Agent queries the web using Tavily.
2. The Reader Agent fetches and extracts content from the most relevant page.
3. The Writer Chain turns the gathered information into a structured report.
4. The Critic Chain reviews the result and suggests improvements.

## Example Usage

Enter a topic such as:

```text
Impact of AI on healthcare in 2026
```

The app will generate a research report and provide feedback on its quality.

## Contributing

Contributions are welcome.

If you would like to improve the project:

1. Fork the repository
2. Create a new branch
3. Make your changes
4. Open a pull request

## License

This project does not currently include a license file. If you plan to publish it publicly, consider adding an open-source license such as MIT or Apache 2.0.
