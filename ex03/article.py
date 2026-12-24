import os
import sys
import json
import html
import re
import urllib.request
import urllib.error

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.7
MAX_TOKENS = 1600
HTML_OUTPUT_FILE = "index.html"
GRID_PLACEHOLDER = "<!-- ARTICLES_GRID -->"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Newsroom — Front Page</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">AI-Generated Press</p>
            <h1 class="publication-name">The Newsroom</h1>
            <p class="publication-tagline">Powered by prompts. Written by you.</p>
        </div>
    </header>
    <main class="container">
        <section class="articles-grid">
            <!-- ARTICLES_GRID -->
        </section>
    </main>
    <footer class="site-footer">
        <p>Agentic 0x0 &mdash; Front Page &mdash; Discovery Piscine AI</p>
    </footer>
    <script>
        const now = new Date();
        const formattedDate = now.toLocaleDateString("en-GB", {
            weekday: "long", year: "numeric", month: "long", day: "numeric"
        });
        document.querySelectorAll(".article-date").forEach((el) => {
            el.textContent = formattedDate;
        });
    </script>
</body>
</html>
"""

def load_env() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    for candidate in [os.path.join(script_dir, ".env"), os.path.join(parent_dir, ".env")]:
        if os.path.isfile(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip().strip('"').strip("'")
            return
    print("\n  [ERROR] .env file not found.\n")
    sys.exit(1)

def get_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key or key == "your_key_here":
        print("\n  [ERROR] GROQ_API_KEY is not set.\n")
        sys.exit(1)
    return key

def call_ai(system_prompt: str, user_prompt: str) -> str:
    api_key = get_api_key()
    payload = json.dumps({
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user", "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }).encode("utf-8")
    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "python-urllib/3",
        },
    )
    print("\n  Sending prompt to the AI...")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        print(f"\n  [ERROR] HTTP {e.code}: {e.read().decode('utf-8')}\n")
        sys.exit(1)
    except OSError:
        print("\n  [ERROR] Could not connect to api.groq.com.\n")
        sys.exit(1)
    print("  Response received.\n")
    return content

def format_article_html(content: str) -> str:
    lines = []
    for raw in content.splitlines():
        line = raw.strip()
        if not line:
            continue
        cleaned = re.sub(r"^\*\*|\*\*$", "", line).strip()
        cleaned = re.sub(r"^\*|\*$", "", cleaned).strip()
        cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", cleaned)
        cleaned = re.sub(r"\*(.+?)\*", r"\1", cleaned)
        lines.append(f"                <p>{html.escape(cleaned)}</p>")
    return "\n".join(lines)

def build_card(section_label: str, content: str) -> str:
    body_html = format_article_html(content)
    return f"""        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">{html.escape(section_label)}</span>
                <span class="article-date"></span>
            </div>
            <div class="article-body">
{body_html}
            </div>
        </article>"""

def write_html(standard_text: str, satirical_text: str, html_file: str = HTML_OUTPUT_FILE) -> None:
    cards = "\n".join([
        build_card("Front Page", standard_text),
        build_card("Satire", satirical_text),
    ])
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE.replace(GRID_PLACEHOLDER, cards))
    print(f"  Both versions injected into '{html_file}'.\n")

# YOUR PROMPTS -- edit only this section
SYSTEM_PROMPT = """
You are Dania Othman, a journalist specializing in technology, AI, and creative craft culture for The Levant Dispatch. Your writing style is clear, observant, and engaging.
"""

BASE_STORY = """
A local collective of independent makers in Irbid launched a weekend pop-up workshop combining handmade candle crafting with simple AI design tools for packaging and labels. Over 120 visitors attended on Saturday, with 30 participants creating their own scented candles and custom-printed stickers in under two hours. The organizers plan to host the workshop monthly starting in January 2027 to support small home-based businesses.
"""

USER_PROMPT = f"""
Write a front-page article about this event:
{BASE_STORY.strip()}

Required structure (plain text, no markdown asterisks):
1. A punchy, specific title.
2. An introduction of 2 to 3 sentences that hooks the reader.
3. A body of 3 to 4 short paragraphs telling the story.
4. A closing quote from someone involved in the event, introduced naturally.
"""

USER_PROMPT_SATIRICAL = f"""
Rewrite the exact same story as dry, deadpan satire for a newspaper satire section, keeping every single fact intact:
{BASE_STORY.strip()}

Required structure (plain text, no markdown asterisks):
1. A punchy, specific satirical title.
2. An introduction of 2 to 3 sentences in dry, deadpan tone.
3. A body of 3 to 4 short paragraphs treating the workshop and AI label tools with exaggerated bureaucratic gravity.
4. A closing quote from someone involved in the event, introduced naturally.
"""

if __name__ == "__main__":
    load_env()
    standard_article = call_ai(SYSTEM_PROMPT, USER_PROMPT)
    satirical_article = call_ai(SYSTEM_PROMPT, USER_PROMPT_SATIRICAL)
    write_html(standard_article, satirical_article)