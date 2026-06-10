# Piccasso

Simplified global image generation service/module for D3MON/Cadence projects.

- Headlessly callable via CLI or Python import.
- Supports OpenAI (DALL-E) and Grok Imagine (extend grok path as needed).
- Agent-friendly: default predictable paths/names for headless agents.
- Worthless flag + sidecar JSON for agent images.
- Janitor to clean up after use (delete worthless/used images).
- Options to enhance prompts, control quality/size/style for better (professional with slight human-like imperfections) results.
- Designed as a module to add to any service.

## Installation

```bash
pip install -e .
# or pip install .
```

Requires OPENAI_API_KEY for openai model.

## Usage

### CLI (headless)

```bash
# Basic
piccasso generate "professional clickbait thumbnail for day 1 of building $1M income engine, slight human mistakes like uneven lines but clean and modern" --output-dir /path/to/folder --filename day1_clickbait.png --model openai --enhance-prompt --size 1024x1024 --quality hd --style vivid

# For agent (default path /tmp/piccasso/agents/myagent/ , worthless flag auto)
piccasso generate "image of live stream thumbnail" --agent-id myagent --name thumbnail

# Janitor
piccasso-janitor --scan-dir /tmp/piccasso --max-age 3600 --dry-run
```

### Python API

```python
from piccasso import generate_image, janitor

path = generate_image(
    "clickbait for Cadence Day 1 live builds and Square payouts",
    output_dir="/tmp/myfolder",
    filename="day1.png",
    model="openai",
    enhance_prompt=True,
    worthless=False  # for human
)

# For agent
path = generate_image("agent temp image", agent_id="mozart-agent-123", worthless=True)

# Clean
janitor(scan_dir="/tmp/piccasso", max_age_seconds=3600)
```

## Agent Defaults & Worthless Flag

- If `agent_id` provided: output to `/tmp/piccasso/agents/{agent_id}/`, filename `{name}_{timestamp}_{shortuuid}.png`, `worthless=True` auto.
- Sidecar `{image}.json` with metadata including `worthless`, `used`, `agent_id`, `created`.
- Agents set `worthless=True`, use image, set `used=True` in meta (or delete manually).
- Janitor scans and deletes images where worthless and (used or old).

## Making it Better

CLI/Python options: --enhance-prompt (LLM improves prompt for pro + slight imperfections), --size, --quality (hd), --style (vivid/natural), --n (variations), model choice.

Extend generator for better Grok Imagine integration.

## Publishing

See publish script or `gh repo create` after git init.

## For Cadence / First Day Images & Clickbait

After install, use to generate images for Day 1 of 90-day ramp that look human-made: professional but with slight mistakes (uneven elements, small smudges, hand-crafted feel but clean).

Example prompts in CADENCE_IMAGE_PROMPTS.md or use the service.

Run the generator for your first day assets.
