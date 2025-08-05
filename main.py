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
    # Git hook arguments that we need to accept but ignore
    parser.add_argument(
        "commit_msg_file", 
        nargs="?", 
        help="Path to the commit message file (provided by git hook)"
    )
    parser.add_argument(
        "commit_source", 
        nargs="?", 
        help="Source of the commit (provided by git hook)"
    )
    parser.add_argument(
        "commit_sha", 
        nargs="?", 
        help="SHA of the commit being amended (provided by git hook)"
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
        if not args.generate_only and not args.commit_msg_file:
            print("No staged changes found. Use 'git add' to stage files first.", file=sys.stderr)
        sys.exit(1)
    
    generator = CommitMessageGenerator()
    commit_message = generator.generate(context)
    
    if args.commit_msg_file:
        try:
            with open(args.commit_msg_file, 'w', encoding='utf-8') as f:
                f.write(commit_message + '\n')
        except Exception as e:
            print(f"Error writing to commit message file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.generate_only:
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