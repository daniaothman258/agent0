import os
import sys
import json
import urllib.request
import urllib.error

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.7
MAX_TOKENS = 800
HTML_OUTPUT_FILE = "index.html"
HTML_PLACEHOLDER = "<!-- AI_OUTPUT -->"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Newsroom</title>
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
        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">Breaking News</span>
                <span class="article-date" id="article-date"></span>
            </div>
            <div class="article-body">
                <!-- AI_OUTPUT -->
            </div>
        </article>
    </main>
    <footer class="site-footer">
        <p>Agentic 0x0 &mdash; Hello, World! &mdash; Discovery Piscine AI</p>
    </footer>
    <script>
        const dateEl = document.getElementById("article-date");
        if (dateEl) {
            const now = new Date();
            dateEl.textContent = now.toLocaleDateString("en-GB", {
                weekday: "long", year: "numeric", month: "long", day: "numeric"
            });
        }
    </script>
</body>
</html>
"""

def load_env() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    for candidate in [os.path.join(script_dir, ".env"), os.path.join(parent_dir, ".env")]:
        if os.path.exists(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip()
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
    print("\n  Sending your prompt to the AI...")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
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

def inject_into_html(content: str, html_file: str = HTML_OUTPUT_FILE) -> None:
    formatted = "\n".join(
        f"        <p>{line.strip()}</p>" if line.strip() else "        <br>"
        for line in content.split("\n")
    )
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE.replace(HTML_PLACEHOLDER, formatted))
    print(f"  Result injected into '{html_file}'.\n")

# YOUR PROMPTS -- edit only this section
SYSTEM_PROMPT = """
You are Dania Othman, a journalist specializing in technology, AI, and creative craft culture for The Levant Dispatch. Your writing style is clear, observant, and engaging.
"""

USER_PROMPT = """
Write a punchy title and a 3-sentence intro for an article about this event:
A local collective of independent makers in Irbid launched a weekend pop-up workshop combining handmade candle crafting with simple AI design tools for packaging and labels. Over 120 visitors attended on Saturday, with 30 participants creating their own scented candles and custom-printed stickers in under two hours. The organizers plan to host the workshop monthly starting in January 2027 to support small home-based businesses.
"""

if __name__ == "__main__":
    load_env()
    result = call_ai(SYSTEM_PROMPT, USER_PROMPT)
    inject_into_html(result)