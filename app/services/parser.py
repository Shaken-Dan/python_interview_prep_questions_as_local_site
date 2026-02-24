import re
import aiofiles
import markdown
from pygments.formatters.html import HtmlFormatter

from app.core.config import settings
from app.schemas.questions import Question


# Markdown renderer with code highlighting extensions
_md = markdown.Markdown(
    extensions=["fenced_code", "codehilite", "tables", "nl2br"],
    extension_configs={
        "codehilite": {
            "css_class": "highlight",
            "guess_lang": True,
        }
    },
)


def _render_html(raw: str) -> str:
    """Convert raw markdown string to HTML. Reset state between calls."""
    _md.reset()
    return _md.convert(raw)


def get_pygments_css() -> str:
    """Return CSS for syntax highlighting to inject into <style> tag."""
    return HtmlFormatter(style="monokai").get_style_defs(".highlight")


async def load_questions() -> tuple[list[Question], list[str]]:
    """
    Async entry point. Reads questions.md from disk and returns:
      - flat list of all Question objects
      - list of topic names
    """
    async with aiofiles.open(settings.questions_file_path, encoding="utf-8") as f:
        content = await f.read()

    return _parse(content)


def _parse(content: str) -> tuple[list[Question], list[str]]:
    """
    Parse raw markdown content into Question objects.

    Heading levels:
      #    → topic    (e.g. "Python", "БД")
      ##   → subtopic (e.g. "Последовательности")
      ###  → question title
      body → answer (everything between ### headings)

    Link-only blocks under ## with no ### title are saved as "📎 Ссылки" entries.
    Headings inside fenced code blocks (``` ... ```) are ignored.
    """
    questions: list[Question] = []
    topics_set: set[str] = set()

    current_topic = ""
    current_subtopic = ""
    current_title = ""
    current_lines: list[str] = []
    question_id = 0
    inside_code_block = False

    def _flush():
        """Save accumulated lines as a Question when we hit a new heading."""
        nonlocal question_id
        if not current_topic:
            return

        raw_answer = "\n".join(current_lines).strip()
        if not raw_answer:
            return

        # If there's no title but there are link lines — treat as a links block
        title = current_title if current_title else "📎 Ссылки"

        question_id += 1
        questions.append(
            Question(
                id=question_id,
                title=title,
                answer=raw_answer,
                answer_html=_render_html(raw_answer),
                topic=current_topic,
                subtopic=current_subtopic,
            )
        )

    for line in content.splitlines():

        # Track fenced code blocks — toggle on opening/closing ```
        if line.strip().startswith("```"):
            inside_code_block = not inside_code_block
            if current_title:
                current_lines.append(line)
            continue

        # Skip heading detection while inside a code block
        if inside_code_block:
            if current_title or current_lines:
                current_lines.append(line)
            continue

        # --- # Topic ---
        if re.match(r"^# (.+)", line):
            _flush()
            current_lines = []
            current_topic = re.match(r"^# (.+)", line).group(1).strip()
            current_subtopic = ""
            current_title = ""
            topics_set.add(current_topic)

        # --- ## Subtopic ---
        elif re.match(r"^## (.+)", line):
            _flush()
            current_lines = []
            current_subtopic = re.match(r"^## (.+)", line).group(1).strip()
            current_title = ""

        # --- ### Question ---
        elif re.match(r"^### (.+)", line):
            _flush()
            current_lines = []
            current_title = re.match(r"^### (.+)", line).group(1).strip()

        # --- Body line (answer or orphan links) ---
        else:
            # collect lines if we have a title OR if it looks like a link/content
            if current_title or (current_subtopic and line.strip()):
                current_lines.append(line)

    # Flush the very last block in the file
    _flush()

    topics_list = sorted(topics_set)
    return questions, topics_list
