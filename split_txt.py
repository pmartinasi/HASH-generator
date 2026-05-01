import os
import argparse

def split_txt_files(input_folder, lines_per_file):
    # Create tmp folder inside input folder
    output_folder = os.path.join(input_folder, "tmp")
    os.makedirs(output_folder, exist_ok=True)

    file_counter = 1  # global counter for output files

    # Iterate through all .txt files
    for filename in sorted(os.listdir(input_folder)):
        if filename.lower().endswith(".txt"):
            file_path = os.path.join(input_folder, filename)
            
            encodings=("utf-8", "latin-1", "cp1252", "utf-16")
            validEnc = 0
            for enc in encodings:
                if(validEnc == 0):
                    last_error = None
                    try:
                        with open(file_path, "r", encoding=str(enc)) as infile:
                            chunk = []
                            print(str(infile))
                            for line in infile:
                                chunk.append(line)

                                if len(chunk) == lines_per_file:
                                    output_name = f"{file_counter:050d}.txt"
                                    output_path = os.path.join(output_folder, output_name)

                                    with open(output_path, "w", encoding="utf-8") as outfile:
                                        outfile.writelines(chunk)

                                    file_counter += 1
                                    chunk = []
                            validEnc = 1
                    except UnicodeDecodeError as e:
                            last_error = e
                    if last_error is not None and validEnc == 0:
                        raise last_error

                # Write remaining lines (if any)
                if chunk:
                    output_name = f"{file_counter:013d}.txt"
                    output_path = os.path.join(output_folder, output_name)

                    with open(output_path, "w", encoding="utf-8") as outfile:
                        outfile.writelines(chunk)

                    file_counter += 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split TXT files into chunks of N lines.")
    parser.add_argument("folder", help="Path to the folder containing .txt files")
    parser.add_argument("lines", type=int, help="Number of lines per output file")

    args = parser.parse_args()

    split_txt_files(args.folder, args.lines)