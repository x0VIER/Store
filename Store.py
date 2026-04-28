import os
import sys
import logging
import re
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("snippet.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

class SnippetGen:
    """
    Extracts high-value code snippets from local files based on tags or structure.
    Designed to help developers build a library of reusable logic.
    """
    def __init__(self, output_file="snippets_library.md"):
        self.output_file = Path(output_file)
        self.snippet_tag = "SNIPPET:" # Look for comments starting with this

    def extract_snippets(self, file_path):
        """
        Scans a file for lines tagged as snippets.
        """
        path = Path(file_path)
        if not path.exists():
            return []

        logging.info(f"Extracting snippets from: {path.name}")
        snippets = []
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            current_snippet = None
            for line in lines:
                if self.snippet_tag in line:
                    if current_snippet:
                        snippets.append(current_snippet)
                    # Start new snippet
                    tag_index = line.find(self.snippet_tag)
                    name = line[tag_index + len(self.snippet_tag):].strip()
                    current_snippet = {"name": name, "content": [], "source": path.name}
                elif current_snippet:
                    # Capture code until empty line or next tag
                    if line.strip():
                        current_snippet["content"].append(line)
                    else:
                        snippets.append(current_snippet)
                        current_snippet = None
            
            if current_snippet:
                snippets.append(current_snippet)
                
            return snippets
        except Exception as e:
            logging.error(f"Failed to read {file_path}: {e}")
            return []

    def save_library(self, all_snippets):
        """
        Saves extracted snippets into a Markdown library.
        """
        if not all_snippets:
            print("No snippets found to save.")
            return

        with open(self.output_file, 'w', encoding='utf-8') as f:
            f.write("# Code Snippets Library\n\n")
            for s in all_snippets:
                f.write(f"## {s['name']}\n")
                f.write(f"*Source: {s['source']}*\n\n")
                f.write("```python\n")
                f.writelines(s["content"])
                f.write("```\n\n")
        
        print(f"Library updated: {len(all_snippets)} snippets saved to {self.output_file}")

    def run(self, target_dir="."):
        print(f"Scanning {target_dir} for reusable snippets...")
        all_found = []
        for root, _, files in os.walk(target_dir):
            for file in files:
                if file.endswith((".py", ".js", ".ts", ".sol")):
                    all_found.extend(self.extract_snippets(Path(root) / file))
        
        self.save_library(all_found)

def main():
    gen = SnippetGen()
    gen.run()

if __name__ == "__main__":
    main()
