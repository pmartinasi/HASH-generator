import sys

def sort_file(input_file, output_file=None):
    # Read all lines from the file
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(input_file, 'r', encoding='cp1252') as f:
            lines = f.readlines()

    # Sort lines alphabetically (case-insensitive)
    lines.sort(key=lambda x: x.lower())

    # Write back to file (overwrite or new file)
    target = output_file if output_file else input_file
    with open(target, 'w', encoding='utf-8') as f:
        f.writelines(lines)

    print(f"File sorted and saved to: {target}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python sort_txt.py input.txt [output.txt]")
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
        sort_file(input_file, output_file)