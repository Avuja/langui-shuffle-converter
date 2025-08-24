#!/usr/bin/env python3
"""
LangUI to Shuffle.dev Converter
Converts LangUI Tailwind components for use in Shuffle.dev

Key Discovery: Every component MUST be wrapped in a single root element
Solution: Wrap ALL components in a container div
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# CUSTOMIZATION: Change this for your library prefix
LIBRARY_PREFIX = "LangUI"

class LangUIToShuffleConverter:
    """Converter for LangUI components to Shuffle.dev format"""
    
    GITHUB_URL = "https://github.com/LangbaseInc/langui.git"
    
    # Component categories available in LangUI
    COMPONENT_CATEGORIES = {
        'alerts': 'components-alerts',
        'badges': 'components-badges',
        'buttons': 'components-buttons',
        'cards': 'components-cards',
        'copy': 'components-copy',
        'pricing': 'components-pricing',
        'prompt-containers': 'components-prompt-containers',
        'prompt-history-panels': 'components-prompt-history-panels',
        'prompt-inputs': 'components-prompt-inputs',
        'prompt-message-inputs': 'components-prompt-message-inputs',
        'prompt-messages': 'components-prompt-messages',
        'prompt-suggestions': 'components-prompt-suggestions',
        'prompts-cards': 'components-prompts-cards',
        'sidebars': 'components-sidebars',
        'toggles': 'components-toggles',
    }
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.langui_dir = Path("langui")
        self.components_dir = self.output_dir / "components"
        
        # Create directories
        self.output_dir.mkdir(exist_ok=True)
        self.components_dir.mkdir(exist_ok=True)
        
    def clone_repository(self):
        """Clone the LangUI repository if not already present"""
        if not self.langui_dir.exists():
            print(f"Cloning LangUI repository...")
            try:
                subprocess.run(
                    ["git", "clone", "--depth", "1", self.GITHUB_URL],
                    check=True,
                    capture_output=True,
                    text=True
                )
                print("✓ Repository cloned successfully")
            except subprocess.CalledProcessError as e:
                print(f"✗ Failed to clone repository: {e}")
                sys.exit(1)
        else:
            print("✓ LangUI repository already exists")
    
    def wrap_component(self, content: str) -> str:
        """
        CRITICAL: Wrap component in a container div
        This ensures Shuffle.dev compatibility
        """
        # Use a simple, clean wrapper
        wrapper_class = "langui-component-wrapper"
        return f'<div class="{wrapper_class}">\n{content}\n</div>'
    
    def process_category(self, category: str) -> List[Dict]:
        """Process all components in a category"""
        components = []
        category_path = self.COMPONENT_CATEGORIES.get(category)
        
        if not category_path:
            print(f"✗ Unknown category: {category}")
            return components
        
        source_path = self.langui_dir / "public" / "components" / category_path
        
        if not source_path.exists():
            print(f"✗ Category path not found: {source_path}")
            return components
        
        # Process all HTML files in the category
        for html_file in sorted(source_path.glob("*.html")):
            print(f"  Processing: {html_file.name}")
            
            # Read component content
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # CRITICAL: Wrap the component
            wrapped_content = self.wrap_component(content)
            
            # Generate output filename
            component_name = html_file.stem
            output_name = f"{category}-{component_name}.html"
            output_path = self.components_dir / output_name
            
            # Write wrapped component
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(wrapped_content)
            
            # Create component metadata
            is_dark = "-dark" in component_name
            display_name = self.generate_display_name(category, component_name, is_dark)
            
            components.append({
                "id": f"langui-{category}-{component_name}",
                "name": display_name,
                "html_file": f"components/{output_name}"
            })
        
        return components
    
    def generate_display_name(self, category: str, component_name: str, is_dark: bool) -> str:
        """Generate a human-readable display name"""
        # Clean up the component name
        clean_name = component_name.replace("-dark", "").replace("-", " ").title()
        
        # Add category prefix and dark mode indicator
        prefix = f"{LIBRARY_PREFIX} - {category.replace('-', ' ').title()}"
        suffix = " (Dark)" if is_dark else ""
        
        return f"{prefix} {clean_name}{suffix}"
    
    def create_config(self, categories_to_process: List[str]):
        """Create the shuffle.config.json file"""
        config = {
            "$schema": "https://shuffle.dev/user-library/schema.json",
            "name": f"{LIBRARY_PREFIX.lower()}-components",
            "description": f"{LIBRARY_PREFIX} Tailwind Components for Shuffle.dev",
            "framework": "tailwind",
            "categories": []
        }
        
        for category in categories_to_process:
            print(f"\nProcessing category: {category}")
            components = self.process_category(category)
            
            if components:
                config["categories"].append({
                    "id": f"langui-{category}",
                    "name": f"{LIBRARY_PREFIX} - {category.replace('-', ' ').title()}",
                    "components": components
                })
                print(f"✓ Added {len(components)} components")
        
        # Write config file
        config_path = self.output_dir / "shuffle.config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        
        print(f"\n✓ Config file created: {config_path}")
        return config
    
    def convert(self, categories: Optional[List[str]] = None):
        """Main conversion process"""
        print(f"=== {LIBRARY_PREFIX} to Shuffle.dev Converter ===\n")
        
        # Clone repository
        self.clone_repository()
        
        # Determine which categories to process
        if categories:
            categories_to_process = categories
        else:
            categories_to_process = list(self.COMPONENT_CATEGORIES.keys())
        
        # Create config and process components
        config = self.create_config(categories_to_process)
        
        # Summary
        total_components = sum(len(cat["components"]) for cat in config["categories"])
        print(f"\n=== Conversion Complete ===")
        print(f"Categories: {len(config['categories'])}")
        print(f"Components: {total_components}")
        print(f"Output: {self.output_dir}/")
        print(f"\nNext step: Upload {self.output_dir}/ contents to Shuffle.dev")


def main():
    """Command-line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description=f"Convert {LIBRARY_PREFIX} components to Shuffle.dev format"
    )
    parser.add_argument(
        "--categories",
        nargs="+",
        help="Specific categories to convert (default: all)"
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Output directory (default: output)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available categories"
    )
    
    args = parser.parse_args()
    
    converter = LangUIToShuffleConverter(args.output)
    
    if args.list:
        print(f"Available {LIBRARY_PREFIX} categories:")
        for category in converter.COMPONENT_CATEGORIES:
            print(f"  - {category}")
        return
    
    converter.convert(args.categories)


if __name__ == "__main__":
    main()
