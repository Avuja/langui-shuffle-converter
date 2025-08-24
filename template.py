#!/usr/bin/env python3
"""
Template Converter for Tailwind Component Libraries to Shuffle.dev
Based on the LangUI converter - Adapt this for your own component library

IMPORTANT DISCOVERY: Shuffle.dev requires EXACTLY ONE root element per component.
SOLUTION: Wrap ALL components in a container div - don't try to detect, just wrap!
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# ==============================================================================
# CUSTOMIZATION SECTION - Update these for your library
# ==============================================================================

# Your library name (used in display names and IDs)
LIBRARY_PREFIX = "YourLibrary"  # e.g., "MaterialUI", "DaisyUI", etc.

# Repository URL (for git clone)
GITHUB_URL = "https://github.com/YourOrg/YourRepo.git"  # Update this!

# Map your component categories to their source paths
# Format: 'category-name': 'path/to/components'
COMPONENT_CATEGORIES = {
    'buttons': 'components/buttons',        # Example: buttons category
    'cards': 'components/cards',            # Example: cards category
    'forms': 'components/forms',            # Example: forms category
    # Add all your categories here...
}

# Path within the repo where components are located
# e.g., "src/components", "public/components", etc.
COMPONENTS_BASE_PATH = "public/components"  # Update this!

# ==============================================================================
# END CUSTOMIZATION SECTION
# ==============================================================================


class ComponentToShuffleConverter:
    """Universal converter for Tailwind component libraries"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.repo_dir = Path(LIBRARY_PREFIX.lower())  # Local repo directory
        self.components_dir = self.output_dir / "components"
        
        # Create directories
        self.output_dir.mkdir(exist_ok=True)
        self.components_dir.mkdir(exist_ok=True)
    
    def clone_repository(self):
        """Clone the repository if not already present"""
        if not self.repo_dir.exists():
            print(f"Cloning {LIBRARY_PREFIX} repository...")
            try:
                subprocess.run(
                    ["git", "clone", "--depth", "1", GITHUB_URL, str(self.repo_dir)],
                    check=True,
                    capture_output=True,
                    text=True
                )
                print("✓ Repository cloned successfully")
            except subprocess.CalledProcessError as e:
                print(f"✗ Failed to clone repository: {e}")
                print(f"  Make sure GITHUB_URL is set correctly: {GITHUB_URL}")
                sys.exit(1)
        else:
            print(f"✓ {LIBRARY_PREFIX} repository already exists")
    
    def wrap_component(self, content: str) -> str:
        """
        CRITICAL: Wrap ALL components in a container div
        This ensures Shuffle.dev compatibility
        
        Don't try to detect if wrapping is needed - ALWAYS wrap!
        This guarantees compatibility and saves hours of debugging.
        """
        wrapper_class = f"{LIBRARY_PREFIX.lower()}-component-wrapper"
        return f'<div class="{wrapper_class}">\n{content}\n</div>'
    
    def process_category(self, category: str) -> List[Dict]:
        """Process all components in a category"""
        components = []
        category_path = COMPONENT_CATEGORIES.get(category)
        
        if not category_path:
            print(f"✗ Unknown category: {category}")
            return components
        
        # Build full path to components
        source_path = self.repo_dir / COMPONENTS_BASE_PATH / category_path
        
        if not source_path.exists():
            print(f"✗ Category path not found: {source_path}")
            print(f"  Check COMPONENTS_BASE_PATH and COMPONENT_CATEGORIES settings")
            return components
        
        # Process all HTML files in the category
        html_files = list(source_path.glob("*.html"))
        
        if not html_files:
            print(f"  No HTML files found in {source_path}")
            # Try looking for other patterns (e.g., .jsx, .vue, etc.)
            # You might need to adapt this based on your library's file format
            return components
        
        for html_file in sorted(html_files):
            print(f"  Processing: {html_file.name}")
            
            # Read component content
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # CRITICAL: Always wrap the component
            wrapped_content = self.wrap_component(content)
            
            # Generate output filename
            component_name = html_file.stem
            output_name = f"{category}-{component_name}.html"
            output_path = self.components_dir / output_name
            
            # Write wrapped component
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(wrapped_content)
            
            # Create component metadata
            display_name = self.generate_display_name(category, component_name)
            
            components.append({
                "id": f"{LIBRARY_PREFIX.lower()}-{category}-{component_name}",
                "name": display_name,
                "html_file": f"components/{output_name}"
            })
        
        return components
    
    def generate_display_name(self, category: str, component_name: str) -> str:
        """Generate a human-readable display name"""
        # Clean up the component name
        clean_name = component_name.replace("-", " ").replace("_", " ").title()
        
        # Add library and category prefix
        category_display = category.replace("-", " ").replace("_", " ").title()
        
        return f"{LIBRARY_PREFIX} - {category_display} {clean_name}"
    
    def create_config(self, categories_to_process: List[str]):
        """Create the shuffle.config.json file"""
        config = {
            "$schema": "https://shuffle.dev/user-library/schema.json",
            "name": f"{LIBRARY_PREFIX.lower()}-components",
            "description": f"{LIBRARY_PREFIX} Tailwind Components for Shuffle.dev",
            "framework": "tailwind",  # Change if using bootstrap or bulma
            "categories": []
        }
        
        for category in categories_to_process:
            print(f"\nProcessing category: {category}")
            components = self.process_category(category)
            
            if components:
                category_display = category.replace("-", " ").replace("_", " ").title()
                config["categories"].append({
                    "id": f"{LIBRARY_PREFIX.lower()}-{category}",
                    "name": f"{LIBRARY_PREFIX} - {category_display}",
                    "components": components
                })
                print(f"✓ Added {len(components)} components")
        
        # CRITICAL: File must be named shuffle.config.json (not config.json)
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
            categories_to_process = list(COMPONENT_CATEGORIES.keys())
        
        # Create config and process components
        config = self.create_config(categories_to_process)
        
        # Summary
        total_components = sum(len(cat["components"]) for cat in config["categories"])
        print(f"\n=== Conversion Complete ===")
        print(f"Categories: {len(config['categories'])}")
        print(f"Components: {total_components}")
        print(f"Output: {self.output_dir}/")
        print(f"\nNext steps:")
        print(f"1. Review the generated components in {self.output_dir}/")
        print(f"2. Create a ZIP file of the {self.output_dir}/ contents")
        print(f"3. Upload to Shuffle.dev via the Custom Components section")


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
    
    converter = ComponentToShuffleConverter(args.output)
    
    if args.list:
        print(f"Available {LIBRARY_PREFIX} categories:")
        for category in COMPONENT_CATEGORIES:
            print(f"  - {category}")
        return
    
    # Check if customization is needed
    if GITHUB_URL == "https://github.com/YourOrg/YourRepo.git":
        print("⚠️  WARNING: You need to customize this script first!")
        print("\nEdit the following variables at the top of the file:")
        print("  - LIBRARY_PREFIX: Your library name")
        print("  - GITHUB_URL: Your repository URL")
        print("  - COMPONENT_CATEGORIES: Your component categories")
        print("  - COMPONENTS_BASE_PATH: Path to components in your repo")
        print("\nSee the comments in the script for guidance.")
        sys.exit(1)
    
    converter.convert(args.categories)


if __name__ == "__main__":
    main()
