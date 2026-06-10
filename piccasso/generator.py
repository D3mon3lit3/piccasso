import os
import time
import json
import uuid
from pathlib import Path
from typing import Optional, Dict, Any
import requests
import openai

def generate_image(
    prompt: str,
    output_dir: Optional[str] = None,
    filename: Optional[str] = None,
    model: str = "openai",
    agent_id: Optional[str] = None,
    worthless: bool = False,
    enhance_prompt: bool = False,
    size: str = "1024x1024",
    quality: str = "standard",
    style: str = "vivid",
    n: int = 1,
    **kwargs: Any
) -> str:
    """
    Generate an image using OpenAI (DALL-E) or Grok Imagine (stub for now).
    Saves to specified or default location.
    For agents: uses predictable defaults, sets worthless flag.
    Returns the path to the saved image.
    """
    if output_dir is None:
        if agent_id:
            output_dir = str(Path(f"/tmp/piccasso/agents/{agent_id}"))
        else:
            output_dir = str(Path("/tmp/piccasso"))
    os.makedirs(output_dir, exist_ok=True)

    if filename is None:
        base_name = kwargs.get("name", "image")
        if agent_id:
            filename = f"{base_name}_{int(time.time())}_{uuid.uuid4().hex[:8]}.png"
        else:
            filename = f"{base_name}_{int(time.time())}.png"

    filepath = str(Path(output_dir) / filename)

    # Enhance prompt if requested (using OpenAI chat for simplicity)
    if enhance_prompt:
        try:
            client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a prompt engineer for image generation. Improve the given prompt for professional, slightly imperfect human-like clickbait style images (small mistakes, hand-crafted feel but clean and professional). Keep it concise."},
                    {"role": "user", "content": f"Improve this prompt: {prompt}"}
                ],
                max_tokens=200
            )
            prompt = response.choices[0].message.content.strip()
            print(f"Enhanced prompt: {prompt}")
        except Exception as e:
            print(f"Prompt enhancement failed: {e}. Using original.")

    if model == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable required for OpenAI model.")
        client = openai.OpenAI(api_key=api_key)
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size=size,
            quality=quality,
            n=n,
            style=style,
        )
        image_url = response.data[0].url
        img_response = requests.get(image_url)
        img_response.raise_for_status()
        with open(filepath, "wb") as f:
            f.write(img_response.content)
    elif model == "grok":
        # Grok Imagine support: placeholder. In this environment, use the imagine tool externally.
        # For production, integrate xAI Grok image API if available, or call external.
        # For now, create a note and placeholder (user can replace with actual Grok call).
        print("Grok Imagine model selected. Using placeholder image. For actual generation, use the imagine tool or extend this function with xAI API.")
        # Create a simple placeholder PNG (1x1 transparent or use a default)
        # To make functional, we'll use a minimal valid PNG bytes.
        placeholder_png = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        with open(filepath, "wb") as f:
            f.write(placeholder_png)
        # TODO: Replace with actual Grok Imagine call when API available.
    else:
        raise ValueError(f"Unsupported model: {model}. Use 'openai' or 'grok'.")

    # Save metadata for worthless flag and agent use
    meta = {
        "prompt": prompt,
        "model": model,
        "worthless": worthless or bool(agent_id),
        "agent_id": agent_id,
        "created": time.time(),
        "used": False,
        "filepath": filepath,
        "options": {"size": size, "quality": quality, "style": style, "n": n, "enhance_prompt": enhance_prompt}
    }
    meta_path = filepath + ".json"
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"Image saved to: {filepath}")
    if meta["worthless"]:
        print(f"Worthless flag set. Janitor will clean after use.")
    return filepath
