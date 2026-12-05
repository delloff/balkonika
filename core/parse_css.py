#!/usr/bin/env python3
"""
Script to parse admin.css and extract the final styles for each selector,
effectively compiling it down to its active state.
"""

import re
from collections import OrderedDict

def parse_css(css_text):
    """
    Parses CSS text and returns a dictionary mapping selectors to their final properties.
    """
    # Dictionary to store final styles for each selector
    styles = {}
    
    # Regular expression to match CSS rules: selector { properties }
    # This is a simplified regex and might not handle all edge cases perfectly,
    # but it should work for the structured nature of this file.
    rule_pattern = re.compile(r'([^{]+)\{([^}]*)\}', re.DOTALL)
    
    # Find all rules
    for match in rule_pattern.finditer(css_text):
        raw_selectors = match.group(1).strip()
        properties = match.group(2).strip()
        
        # Split multiple selectors (e.g., a, b, c { ... })
        selector_list = [s.strip() for s in raw_selectors.split(',')]
        
        for selector in selector_list:
            # Store the properties for the selector, overwriting any previous ones.
            # This naturally keeps the "last" definition for each unique selector.
            styles[selector] = properties
    
    return styles

def write_compiled_css(styles, output_file_path):
    """
    Writes the compiled CSS to a new file.
    """
    with open(output_file_path, 'w', encoding='utf-8') as f:
        for selector, properties in styles.items():
            f.write(f"{selector} {{{properties}}}\n\n")


if __name__ == "__main__":
    input_file_path = r"d:\projects\balkonika\core\static\css\admin.css"
    output_file_path = r"d:\projects\balkonika\core\static\css\admin_compiled.css"
    
    print(f"Parsing CSS from {input_file_path}...")
    with open(input_file_path, 'r', encoding='utf-8') as f:
        css_content = f.read()

    final_styles = parse_css(css_content)
    
    print(f"Writing compiled CSS to {output_file_path}...")
    write_compiled_css(final_styles, output_file_path)
    
    print("CSS compilation complete.")
    print(f"Number of unique selectors found: {len(final_styles)}")