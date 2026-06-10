import argparse
import sys
from .generator import generate_image
from .janitor import janitor

def main():
    parser = argparse.ArgumentParser(description="Piccasso - Global image gen service for D3MON/Cadence. Headless with agent support.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Generate subcommand
    gen_parser = subparsers.add_parser("generate", help="Generate image from prompt")
    gen_parser.add_argument("prompt", help="Text description for the image")
    gen_parser.add_argument("--output-dir", help="Output folder (default: /tmp/piccasso or /tmp/piccasso/agents/{agent_id})")
    gen_parser.add_argument("--filename", help="Output filename (default: based on name or timestamp)")
    gen_parser.add_argument("--model", default="openai", choices=["openai", "grok"], help="Model to use (openai for DALL-E, grok for Grok Imagine - extend as needed)")
    gen_parser.add_argument("--agent-id", help="Agent ID for default predictable paths and worthless flag")
    gen_parser.add_argument("--worthless", action="store_true", help="Mark as worthless (for agents, auto if agent-id)")
    gen_parser.add_argument("--enhance-prompt", action="store_true", help="Use LLM to improve the prompt for better results (professional with slight human imperfections)")
    gen_parser.add_argument("--size", default="1024x1024", help="Image size (e.g. 1024x1024, 1792x1024)")
    gen_parser.add_argument("--quality", default="standard", choices=["standard", "hd"], help="Quality")
    gen_parser.add_argument("--style", default="vivid", choices=["vivid", "natural"], help="Style")
    gen_parser.add_argument("--n", type=int, default=1, help="Number of images")
    gen_parser.add_argument("--name", help="Base name for default filename")
    gen_parser.add_argument("--output-dir", help="Explicit output dir (overrides agent defaults)")

    # Janitor subcommand
    jan_parser = subparsers.add_parser("janitor", help="Run janitor to clean worthless images")
    jan_parser.add_argument("--scan-dir", default="/tmp/piccasso", help="Dir to scan")
    jan_parser.add_argument("--max-age", type=int, default=3600, help="Seconds before cleaning unused worthless")
    jan_parser.add_argument("--force", action="store_true", help="Force delete all worthless")
    jan_parser.add_argument("--dry-run", action="store_true", help="Report only, no delete")

    args = parser.parse_args()

    if args.command == "generate":
        try:
            path = generate_image(
                prompt=args.prompt,
                output_dir=args.output_dir,
                filename=args.filename,
                model=args.model,
                agent_id=args.agent_id,
                worthless=args.worthless or bool(args.agent_id),
                enhance_prompt=args.enhance_prompt,
                size=args.size,
                quality=args.quality,
                style=args.style,
                n=args.n,
                name=getattr(args, 'name', None)
            )
            print(f"Generated: {path}")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.command == "janitor":
        janitor(
            scan_dir=args.scan_dir,
            max_age_seconds=args.max_age,
            force=args.force,
            dry_run=args.dry_run
        )

if __name__ == "__main__":
    main()
