#!/usr/bin/env python3
"""
Robust Script to parse admin.css and extract the final styles for each selector,
effectively compiling it down to its active state. It correctly handles nested braces.
"""

import re
from collections import OrderedDict

def parse_css(css_text):
    """
    Parses CSS text and returns a dictionary mapping selectors to their final properties.
    Uses a stack to correctly handle nested braces.
    """
    styles = OrderedDict()
    i = 0
    n = len(css_text)
    
    while i < n:
        # Skip whitespace and comments
        if css_text[i].isspace():
            i += 1
            continue
        
        if css_text[i:i+2] == '/*':
            end_comment = css_text.find('*/', i + 2)
            if end_comment != -1:
                i = end_comment + 2
                continue
            else:
                # Unclosed comment, treat as content or skip?
                i += 1
                continue
        
        # Find the opening brace '{'
        open_brace_pos = css_text.find('{', i)
        if open_brace_pos == -1:
            break # No more rules

        # Extract the selector part
        raw_selectors = css_text[i:open_brace_pos].strip()
        
        # Find the matching closing brace '}'
        j = open_brace_pos + 1
        brace_count = 1
        while j < n and brace_count > 0:
            if css_text[j] == '{':
                brace_count += 1
            elif css_text[j] == '}':
                brace_count -= 1
            j += 1
        
        if brace_count != 0:
            print(f"Warning: Unmatched braces starting at position {i}")
            i = j
            continue

        # Extract properties
        properties = css_text[open_brace_pos + 1:j - 1].strip()
        
        # Split multiple selectors (e.g., a, b, c { ... })
        selector_list = [s.strip() for s in raw_selectors.split(',')]
        
        for selector in selector_list:
            # Store the properties for the selector, overwriting any previous ones.
            # This naturally keeps the "last" definition for each unique selector.
            # We normalize whitespace in the selector name for consistency.
            normalized_selector = ' '.join(selector.split())
            styles[normalized_selector] = properties

        i = j # Move index past the closing brace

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