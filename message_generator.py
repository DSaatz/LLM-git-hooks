import sys, json, os
from typing import Dict
from openai import OpenAI


class CommitMessageGenerator:
    """Generates commit messages using OpenAI API."""
    
    def __init__(self, prompt_file: str = "prompt.txt"):
        """
        Initialize commit message generator.
        
        Args:
            prompt_file (str): Path to file containing system prompt
            
        Raises:
            SystemExit: If prompt file doesn't exist or API key is missing
        """
        # If prompt_file is just a filename, look for it in the script's directory
        if not os.path.dirname(prompt_file):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            prompt_file = os.path.join(script_dir, prompt_file)
        
        self.prompt = self._load_prompt(prompt_file)
        self.client = self._initialize_client()
    
    def _load_prompt(self, prompt_file: str) -> str:
        """
        Load system prompt from file.
        
        Args:
            prompt_file (str): Path to prompt file
            
        Returns:
            str: Content of prompt file
            
        Raises:
            SystemExit: If prompt file doesn't exist or can't be read
        """
        try:
            with open(prompt_file, "r", encoding='utf-8') as f:
                return f.read().strip()
        except FileNotFoundError:
            print(f"Error: Prompt file '{prompt_file}' not found.", file=sys.stderr)
            sys.exit(1)
        except IOError as e:
            print(f"Error reading prompt file: {e}", file=sys.stderr)
            sys.exit(1)
    
    def _initialize_client(self) -> OpenAI:
        """
        Initialize OpenAI client with OpenRouter configuration.
        
        Returns:
            OpenAI: Configured OpenAI client
            
        Raises:
            SystemExit: If API key is not set
        """
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            print("Error: OPENROUTER_API_KEY environment variable not set.", file=sys.stderr)
            sys.exit(1)
        
        return OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
    
    def generate(self, context: Dict[str, any]) -> str:
        """
        Generate commit message based on provided context.
        
        Args:
            context (Dict[str, any]): Context information for commit message generation
            
        Returns:
            str: Generated commit message
            
        Raises:
            SystemExit: If API call fails
        """
        try:
            response = self.client.chat.completions.create(
                model="openrouter/horizon-beta",
                messages=[
                    {"role": "system", "content": self.prompt},
                    {"role": "user", "content": json.dumps(context, indent=2)}
                ],
                max_tokens=150,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Error generating commit message: {e}", file=sys.stderr)
            sys.exit(1)
