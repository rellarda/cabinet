import os
from pathlib import Path

def read_file_content(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def process_directory(directory, output_file, important_files=None):
    if important_files is None:
        important_files = ['models.py', 'views.py', 'urls.py', 'forms.py']
    
    # Write directory header
    output_file.write(f"\n## {directory} Application\n")
    output_file.write(f"[Application: {directory}/]\n\n")
    
    # Process Python files
    for file in important_files:
        file_path = Path(directory) / file
        if file_path.exists():
            output_file.write(f"### {file}\n")
            output_file.write(f"[File: {directory}/{file}]\n")
            content = read_file_content(file_path)
            output_file.write(content)
            output_file.write("\n\n")
    
    # Process templates
    templates_dir = Path(directory) / 'templates' / directory
    if templates_dir.exists():
        output_file.write(f"### Templates\n")
        output_file.write(f"[Directory: {directory}/templates/]\n\n")
        for template_file in templates_dir.glob('*.html'):
            output_file.write(f"#### {template_file.name}\n")
            output_file.write(f"[File: {directory}/templates/{directory}/{template_file.name}]\n")
            content = read_file_content(template_file)
            output_file.write(content)
            output_file.write("\n\n")

def main():
    # List of applications to process
    applications = ['user', 'course', 'problem', 'material', 'homework', 'base']
    
    with open('listing.txt', 'w', encoding='utf-8') as f:
        f.write("# Code Listing\n")
        f.write("# This file contains a comprehensive listing of significant code files from the project\n")
        f.write("# Files are organized by application and include their full paths\n\n")
        
        # Process each application
        for app in applications:
            if os.path.exists(app):
                process_directory(app, f)

if __name__ == "__main__":
    main() 