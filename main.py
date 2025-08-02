import argparse, os, sys, json
from git_repository import GitRepository
from context_extracor import ContextExtractor
from message_generator import CommitMessageGenerator


def load_environment():
    """Load environment variables from .env file in the script's directory."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    env_file = os.path.join(script_dir, '.env')
    
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    # Remove quotes if present
                    value = value.strip()
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    os.environ[key.strip()] = value


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Generate AI-powered git commit messages")
    parser.add_argument(
        "--generate-only",
        action="store_true",
        help="Only generate and print the commit message (used by git hooks)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show context information"
    )
    return parser.parse_args()


def main():
    """
    Main function that orchestrates the commit message generation process.
    """
    load_environment()
    
    args = parse_arguments()
    
    repo_root = GitRepository.get_root_path()
    os.chdir(repo_root)
    
    context_extractor = ContextExtractor(repo_root)
    context = context_extractor.gather_all_context()
    
    if not context["files_changed"]:
        if not args.generate_only:
            print("No staged changes found. Use 'git add' to stage files first.", file=sys.stderr)
        sys.exit(1)
    
    generator = CommitMessageGenerator()
    commit_message = generator.generate(context)
    
    if args.generate_only:
        # For git hooks, we typically want just the first line (summary)
        first_line = commit_message.split('\n')[0].strip()
        print(first_line)
    else:
        if args.verbose:
            print("=== Context ===")
            print(json.dumps(context, indent=2))
            print("\n=== Generated Commit Message ===")
        print(commit_message)


if __name__ == "__main__":
    main()