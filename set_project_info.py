import os
import sys

# Define allowed file extensions (lowercase for consistency)
TARGET_EXTENSIONS = {
    ".txt",
    ".py",
    ".md",
    ".json",
    ".html",
    ".css",
    ".js",
    ".ipynb",
    ".cfg",
    ".toml",
}

# Define allowed filenames with no extension
TARGET_FILENAMES = {"Dockerfile", "Makefile", "README", "LICENSE"}


def replace_in_file(file_path: str, old: str, new: str):
    """Replace old string with new string inside a file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        # Skip binary or non-text files
        return

    if old not in content:
        return  # No changes needed

    content = content.replace(old, new)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated file content: {file_path}")


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <new_string>")
        sys.exit(1)

    old_string, new_string = "backup_dropbox", sys.argv[1]

    # Collect directories to rename (exact match)
    dirs_to_rename = []

    # Walk top-down to prune hidden dirs before descent
    for root, dirs, files in os.walk(os.getcwd(), topdown=True, followlinks=False):
        # Remove hidden dirs and symlinks
        pruned = []
        for d in dirs:
            full_path = os.path.join(root, d)
            if os.path.islink(full_path) or d.startswith("."):
                continue
            pruned.append(d)
            if d == old_string:
                dirs_to_rename.append(full_path)
        dirs[:] = pruned  # apply pruning

        # Process files
        for filename in files:
            file_path = os.path.join(root, filename)
            if os.path.islink(file_path):
                continue  # skip symlinks

            _, ext = os.path.splitext(filename)

            # Determine replacement string for this file
            if ext.lower() in (".py", ".ipynb"):
                # Replace dash with underscore for Python identifiers
                file_new_string = new_string.replace("-", "_")
            else:
                file_new_string = new_string

            # Replace contents if eligible
            if ext.lower() in TARGET_EXTENSIONS or filename in TARGET_FILENAMES:
                replace_in_file(file_path, old_string, file_new_string)

            # Rename file if old string is in the filename
            if old_string in filename:
                if ext.lower() in (".py", ".ipynb"):
                    new_filename = filename.replace(old_string, file_new_string)
                else:
                    new_filename = filename.replace(old_string, new_string)
                new_path = os.path.join(root, new_filename)
                if new_path != file_path:
                    try:
                        os.rename(file_path, new_path)
                        print(f"Renamed file: {file_path} -> {new_path}")
                    except FileExistsError:
                        print(f"Skipped rename (target exists): {new_path}")
                    except OSError as e:
                        print(f"Failed to rename file {file_path}: {e}")

    # Rename directories deepest-first
    dirs_to_rename.sort(key=lambda p: p.count(os.sep), reverse=True)
    dirs_new_string = new_string.replace("-", "_")
    for old_path in dirs_to_rename:
        parent = os.path.dirname(old_path)
        new_path = os.path.join(parent, dirs_new_string)
        if not os.path.exists(old_path):
            continue
        try:
            os.rename(old_path, new_path)
            print(f"Renamed directory: {old_path} -> {new_path}")
        except FileExistsError:
            print(f"Skipped directory rename (target exists): {new_path}")
        except OSError as e:
            print(f"Failed to rename directory {old_path}: {e}")


if __name__ == "__main__":
    main()
