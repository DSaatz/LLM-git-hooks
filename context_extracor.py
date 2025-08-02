from git_repository import GitRepository
from typing import List, Dict
from pathlib import Path
from collections import defaultdict

class ContextExtractor:
    """Extracts context information for commit message generation."""
    
    def __init__(self, repo_root: str):
        """
        Initialize context extractor.
        
        Args:
            repo_root (str): Path to repository root
        """
        self.repo_root = Path(repo_root)
    
    def get_diff_context(self, full_diff: str) -> str:
        """
        Extract meaningful lines from git diff (additions and deletions only).
        
        Args:
            full_diff (str): Full git diff output
            
        Returns:
            str: Filtered diff containing only changed lines
        """
        context_lines = []
        for line in full_diff.splitlines():
            if line.startswith(('+', '-')) and not line.startswith(('+++', '---')):
                context_lines.append(line)
        return "\n".join(context_lines)
    
    def get_readme_content(self) -> str:
        """
        Read README.md content if it exists.
        
        Returns:
            str: README content or empty string if file doesn't exist
        """
        readme_path = self.repo_root / "README.md"
        try:
            return readme_path.read_text(encoding='utf-8').strip()
        except (FileNotFoundError, IOError):
            return ""
    
    def generate_directory_tree(self, files: List[str]) -> str:
        """
        Generate a tree-like directory structure from file list.
        
        Args:
            files (List[str]): List of file paths
            
        Returns:
            str: Tree representation of directory structure
        """
        if not files:
            return ""
        
        # Build nested dictionary representing directory structure
        tree = lambda: defaultdict(tree)
        root = tree()
        
        for file_path in files:
            parts = file_path.split('/')
            current = root
            for part in parts:
                current = current[part]
        
        def render_tree(node: defaultdict, prefix: str = "") -> List[str]:
            """Recursively render tree structure with proper formatting."""
            output = []
            sorted_items = sorted(node.items())
            
            for i, (name, children) in enumerate(sorted_items):
                is_last = i == len(sorted_items) - 1
                connector = "└── " if is_last else "├── "
                output.append(f"{prefix}{connector}{name}")
                
                if children:
                    extension = "    " if is_last else "│   "
                    output.extend(render_tree(children, prefix + extension))
            
            return output
        
        return "\n".join(render_tree(root))
    
    def gather_all_context(self) -> Dict[str, any]:
        """
        Gather all context information needed for commit message generation.
        
        Returns:
            Dict[str, any]: Dictionary containing all context information
        """
        full_diff = GitRepository.get_staged_diff()
        changed_files = GitRepository.get_changed_files()
        tracked_files = GitRepository.get_tracked_files()
        
        return {
            "diff": full_diff,
            "diff_context": self.get_diff_context(full_diff),
            "files_changed": changed_files,
            "readme": self.get_readme_content(),
            "dir_structure": self.generate_directory_tree(tracked_files)
        }