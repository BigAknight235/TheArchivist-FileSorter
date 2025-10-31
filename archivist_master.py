import os
import shutil
import argparse 
from typing import Dict, List, Optional

# --- GLOBAL FLAG ---
# This is set by argparse in the main function.
is_dry_run = False

# CENTRAL CONFIGURATION: single, central dictionary
CENTRAL_CATEGORIES: Dict[str, List[str]] = {
    "01_Games": ["steam", "epic", ".lnk", ".exe", "game", "gog", "itch.io", "ubisoft", "origin"],
    "02_Documents": [".pdf", ".doc", ".docx", ".txt", "resume", "report", "thesis", ".xls", ".xlsx", ".ppt", ".pptx"],
    "03_Images": [".png", ".jpg", ".jpeg", ".gif", "screenshot", "photo", "wallpaper", "pic", "camera roll", ".svg", ".bmp", ".tiff", ".raw", ".psd", ".ai"], 
    "04_Videos": [".mp4", ".mkv", ".mov", "video", "movie", ".webm", ".avi", ".flv", ".wmv"],
    "05_Audio": [".mp3", ".wav", ".flac", "music", "podcast", "sound board", "sound effect", ".aac", ".ogg", ".m4a"],
    "06_Archives": [".zip", ".rar", ".7z", ".tar", ".gz", "archive", ".iso", ".dmg"],
    "07_Applications": [".msi", ".exe", ".app", "installer", "setup", ".dmg", ".deb", ".rpm"],
    "08_Projects": ["project", "workspace", ".py", ".js", ".java", "texture", "vivid", ".cpp", ".c", ".cs", ".rb", ".go", ".rs", ".html", ".css"],
    "09_Torrents": [".torrent", "torrent", "seed", "leech"],
    "10_Unsorted": []  # catch-all target
}

# ----------------------------------------------------
# Phase 5: Secondary Folder Sort (Sorts sub-categories by size)
# ----------------------------------------------------
def sort_sub_categories_by_size(source_dir: str, categories: Dict[str, List[str]], changes_log: Dict[str, int]) -> None:
    """ Sorts the sub-categories inside the deep-sorted container folders by size (largest first). """
    print("\n5. Phase 5: Secondary Sort (Sorting sub-folders by Size)...")
    
    for category_name in categories:
        top_level_path = os.path.join(source_dir, category_name)
        if not os.path.isdir(top_level_path) or category_name == "10_Unsorted":
            continue
            
        for container_folder in os.listdir(top_level_path):
            container_path = os.path.join(top_level_path, container_folder)
            if not os.path.isdir(container_path):
                continue
                
            sub_folders = []
            
            # 1. Collect all sub-folders and their total size
            for sub_folder_name in os.listdir(container_path):
                sub_folder_path = os.path.join(container_path, sub_folder_name)
                if os.path.isdir(sub_folder_path):
                    # Calculate total size of all files in the sub-folder
                    total_size = sum(os.path.getsize(os.path.join(sub_folder_path, f)) 
                                     for f in os.listdir(sub_folder_path) if os.path.isfile(os.path.join(sub_folder_path, f)))
                    sub_folders.append((sub_folder_name, sub_folder_path, total_size))

            # 2. Sort the list by size (descending)
            sub_folders.sort(key=lambda x: x[2] * -1) 
            
            # 3. Rename the folders with a numeric prefix (01_, 02_, etc.)
            for index, (old_name, old_path, size) in enumerate(sub_folders):
                new_prefix = f"{index + 1:02d}_"
                
                if old_name.startswith(new_prefix):
                    continue

                if len(old_name) > 3 and old_name[2] == '_':
                    base_name = old_name[3:]
                else:
                    base_name = old_name
                    
                new_name = new_prefix + base_name
                new_path = os.path.join(container_path, new_name)
                
                # --- DRY RUN GUARDRAIL ---
                if not is_dry_run:
                    try:
                        os.rename(old_path, new_path)
                        changes_log['folders_sorted'] = changes_log.get('folders_sorted', 0) + 1
                        print(f"    [SORTED] {container_folder}/{old_name} -> {new_name}")
                    except Exception as e:
                        print(f"    [ERROR] Failed to rename folder for secondary sort: {e}")
                else:
                    changes_log['folders_sorted'] = changes_log.get('folders_sorted', 0) + 1
                    print(f"    [DRY RUN: SORTED] {container_folder}/{old_name} -> {new_name}")

# ----------------------------------------------------
# Configuration / Prep
# ----------------------------------------------------
def get_source_directory() -> str:
    """ Prompt user for source directory. """
    while True:
        path = input("Enter the directory path to organize: ").strip()
        if not os.path.exists(path):
            print(f"Error: The path '{path}' does not exist. Please try again.")
            continue
        if not os.path.isdir(path):
            print(f"Error: The path '{path}' is not a directory. Please enter a valid directory path.")
            continue
        return os.path.abspath(path)

def ensure_category_folders(source_dir: str, categories: Dict[str, List[str]]) -> None:
    """ Ensure every standardized category folder exists. """
    for cat in categories:
        category_path = os.path.join(source_dir, cat)
        
        # --- DRY RUN GUARDRAIL ---
        if not os.path.isdir(category_path):
            if not is_dry_run:
                try:
                    os.makedirs(category_path, exist_ok=True)
                    print(f"  [CREATED] {cat}/")
                except OSError as e:
                    print(f"Warning: Could not create directory {cat} due to error: {e}")
            else:
                 print(f"  [DRY RUN: CREATED] {cat}/")

# ----------------------------------------------------
# Matching Helpers
# ----------------------------------------------------
def match_category_by_name(name: str, categories: Dict[str, List[str]]) -> Optional[str]:
    """ Case-insensitive matching against keywords/extensions. """
    lower_name = name.lower()
    ext = os.path.splitext(name)[1].lower() 

    for category_key, keywords in categories.items():
        if category_key == "10_Unsorted":
            continue

        for keyword in keywords:
            if keyword.startswith('.') and keyword == ext:
                return category_key
            
            elif not keyword.startswith('.') and keyword in lower_name:
                return category_key
    return None

def is_standard_category_folder(name: str, categories: Dict[str, List[str]]) -> bool:
    """ Return True if name is one of the standardized category keys. """
    return name in categories

# ----------------------------------------------------
# Phase 1: Folder Standardization (Relabel/Move/Merge)
# ----------------------------------------------------
def standardize_folders(source_dir: str, categories: Dict[str, List[str]], changes_log: Dict[str, int]) -> None:
    """ Renames non-standard folders to standardized category names. Handles conflicts by merging contents. """
    for entry in os.listdir(source_dir):
        source_path = os.path.join(source_dir, entry)
        
        if not os.path.isdir(source_path):
            continue
        if is_standard_category_folder(entry, categories):
            continue
            
        matched_category = match_category_by_name(entry, categories)
        
        if matched_category:
            target_path = os.path.join(source_dir, matched_category)
            
            # --- CONFLICT RESOLUTION (MERGE) ---
            if os.path.exists(target_path):
                print(f"  [MERGE] Conflict: '{entry}' matches '{matched_category}', but target exists. Merging contents...")
                
                # --- DRY RUN GUARDRAIL ---
                if not is_dry_run:
                    try:
                        for item in os.listdir(source_path):
                            item_source_path = os.path.join(source_path, item)
                            item_target_path = os.path.join(target_path, item)

                            if os.path.exists(item_target_path):
                                base_name, ext = os.path.splitext(item)
                                counter = 0
                                while os.path.exists(item_target_path):
                                    counter += 1
                                    new_file_name = f"{base_name} (merged {counter}){ext}"
                                    item_target_path = os.path.join(target_path, new_file_name)
                                
                                shutil.move(item_source_path, item_target_path)
                                print(f"    [RENAMED/MERGED] '{item}' saved as '{os.path.basename(item_target_path)}'")
                            else:
                                shutil.move(item_source_path, item_target_path)
                                
                        os.rmdir(source_path)
                        changes_log['folders_standardized'] += 1
                        print(f"  [SUCCESS] Merged and removed '{entry}'.")
                    except Exception as e:
                        print(f"  [ERROR] Failed to merge '{entry}' into '{matched_category}': {e}")
                else:
                    print(f"  [DRY RUN: MERGED] Contents of '{entry}' would be moved into '{matched_category}' and '{entry}' removed.")

            # --- SIMPLE RENAME ---
            else:
                # --- DRY RUN GUARDRAIL ---
                if not is_dry_run:
                    try:
                        os.rename(source_path, target_path)
                        changes_log['folders_standardized'] += 1
                        print(f"  [RENAME] '{entry}' -> '{matched_category}'")
                    except Exception as e:
                        print(f"  [ERROR] Failed to rename '{entry}' to '{matched_category}': {e}")
                else:
                    print(f"  [DRY RUN: RENAME] '{entry}' -> '{matched_category}'")

# ----------------------------------------------------
# Phase 2 Helper: Deep Sort (Adaptive Sub-Categorization)
# ----------------------------------------------------
def recursive_sort_folder(folder_path: str, parent_target_path: str, matched_category: str, categories: Dict[str, List[str]], changes_log: Dict[str, int]) -> None:
    """ Recursively sorts the contents of a matched folder into new sub-category folders. """
    original_folder_name = os.path.basename(folder_path)
    sub_category_path = os.path.join(parent_target_path, original_folder_name)
    
    if not is_dry_run:
        os.makedirs(sub_category_path, exist_ok=True)
    
    files_sorted_count = 0

    for root, dirs, files in os.walk(folder_path, topdown=False):
        for file in files:
            source_file_path = os.path.join(root, file)
            file_match_category = match_category_by_name(file, categories)
            
            if file_match_category:
                sub_folder_name = file_match_category.split('_', 1)[1] 
                final_target_folder = os.path.join(sub_category_path, sub_folder_name)
                
                if not is_dry_run:
                    os.makedirs(final_target_folder, exist_ok=True)
                
                try:
                    # --- CONFLICT RESOLUTION FOR FILES ---
                    base_name, ext = os.path.splitext(file)
                    counter = 0
                    final_target_path = os.path.join(final_target_folder, file) 
                    
                    while os.path.exists(final_target_path):
                        counter += 1
                        new_file_name = f"{base_name} ({counter}){ext}"
                        final_target_path = os.path.join(final_target_folder, new_file_name)

                    # --- DRY RUN GUARDRAIL ---
                    if not is_dry_run:
                        shutil.move(source_file_path, final_target_path)
                        files_sorted_count += 1
                    else:
                        files_sorted_count += 1 

                    if counter > 0:
                        print(f"    [RENAMED] '{file}' saved as '{os.path.basename(final_target_path)}'")
                    
                    if is_dry_run:
                        print(f"    [DRY RUN: MOVED] '{file}' -> '{matched_category}/{original_folder_name}/{sub_folder_name}/'")
                
                except shutil.Error as e:
                    print(f"    [ERROR] Failed to move '{file}': {e}")

    # 4. Clean up the original folder (try to delete)
    try:
        # --- DRY RUN GUARDRAIL ---
        if not is_dry_run:
            shutil.rmtree(folder_path) 
            changes_log['folders_standardized'] += 1
            changes_log['files_moved'] += files_sorted_count
            print(f"  [SUCCESS] Deep-sorted and removed '{original_folder_name}'. Files sorted: {files_sorted_count}")
        else:
            changes_log['folders_standardized'] += 1
            changes_log['files_moved'] += files_sorted_count
            print(f"  [DRY RUN: SUCCESS] Deep-sorted and '{original_folder_name}' would be removed. Files sorted: {files_sorted_count}")
    
    except OSError as e:
        print(f"  [NOTE] Folder '{original_folder_name}' could not be deleted after deep sort ({e}). It will be moved to 10_Unsorted in the final Catch-All phase.")

# ----------------------------------------------------
# Phase 2: File & New Item Sorting
# ----------------------------------------------------
def sort_items(source_dir: str, categories: Dict[str, List[str]], changes_log: Dict[str, int]) -> None:
    """ Handles files and initiates Deep Sort for matched folders. """
    for item in os.listdir(source_dir):
        source_path = os.path.join(source_dir, item)
        
        if item == os.path.basename(__file__) or is_standard_category_folder(item, categories):
            continue
            
        destination_category = match_category_by_name(item, categories)
        
        if destination_category:
            target_path = os.path.join(source_dir, destination_category)
            
            # --- HANDLE FOLDERS (Deep Sort) ---
            if os.path.isdir(source_path):
                print(f"  [DEEP SORT] Folder '{item}' matched '{destination_category}/'. Sorting contents...")
                recursive_sort_folder(source_path, target_path, destination_category, categories, changes_log)
                continue
                
            # --- HANDLE FILES (Direct Move) ---
            else:
                final_target_path = os.path.join(target_path, item)
                try:
                    # --- CONFLICT RESOLUTION FOR FILES ---
                    base_name, ext = os.path.splitext(item)
                    counter = 0
                    final_target_path = os.path.join(target_path, item)
                    
                    while os.path.exists(final_target_path):
                        counter += 1
                        new_file_name = f"{base_name} ({counter}){ext}"
                        final_target_path = os.path.join(target_path, new_file_name)

                    # --- DRY RUN GUARDRAIL ---
                    if not is_dry_run:
                        shutil.move(source_path, final_target_path)
                        changes_log['files_moved'] += 1
                    else:
                        changes_log['files_moved'] += 1
                    
                    if counter > 0:
                        print(f"  [RENAMED/MOVED] '{item}' saved as '{os.path.basename(final_target_path)}' -> '{destination_category}/'")
                    elif is_dry_run:
                         print(f"  [DRY RUN: MOVED] '{item}' -> '{destination_category}/'")
                    else:
                         print(f"  [MOVED] '{item}' -> '{destination_category}/'")
                        
                except Exception as e:
                    print(f"  [ERROR] Failed to move file '{item}': {e}")

# ----------------------------------------------------
# Phase 4: Catch-All
# ----------------------------------------------------
def move_to_unsorted(source_dir: str, categories: Dict[str, List[str]], changes_log: Dict[str, int], unsorted_key: str = "10_Unsorted") -> None:
    """ Move any remaining items into the catch-all folder. """
    unsorted_path = os.path.join(source_dir, unsorted_key)
    
    for item in os.listdir(source_dir):
        source_path = os.path.join(source_dir, item)
        
        if item == os.path.basename(__file__) or is_standard_category_folder(item, categories):
            continue
            
        # --- DRY RUN GUARDRAIL ---
        if not is_dry_run:
            try:
                shutil.move(source_path, os.path.join(unsorted_path, item))
                changes_log['unclassified_items'] += 1
                print(f"  [UNSORTED] '{item}' -> '{unsorted_key}/'")
            except shutil.Error as e:
                print(f"  [CONFLICT] Could not move '{item}' to Unsorted: {e}")
            except Exception as e:
                print(f"  [ERROR] Failed to move '{item}' to Unsorted: {e}")
        else:
            changes_log['unclassified_items'] += 1
            print(f"  [DRY RUN: UNSORTED] '{item}' -> '{unsorted_key}/'")


# ----------------------------------------------------
# Main Orchestration
# ----------------------------------------------------
def main():
    """ Orchestrates the sorting process and provides a summary. """
    
    global is_dry_run 
    # Use argparse to handle the dry run flag
    try:
        parser = argparse.ArgumentParser(description="The Archivist: File Sorting Script.")
        parser.add_argument('--dry-run', '-d', action='store_true', 
                            help='Execute the script in simulation mode (no files are moved or deleted).')
        args = parser.parse_args()
        is_dry_run = args.dry_run
    except SystemExit:
        # Handles environments where argparse might trigger a SystemExit (e.g., some IDEs)
        pass

    # FIX: Initializing all summary keys
    changes_log = {
        'files_moved': 0,
        'folders_standardized': 0,
        'new_categories_created': 0, # Kept for potential future use/completeness
        'unclassified_items': 0,
        'folders_sorted': 0 # New key for secondary sort
    }

    print("--- The Archivist: File Sorting Script ---")
    if is_dry_run:
        print("!!! RUNNING IN DRY RUN MODE - NO CHANGES WILL BE MADE TO YOUR FILE SYSTEM !!!")
    
    try:
        source_dir = get_source_directory()
        print(f"Source directory set to: {source_dir}")
        
        print("\n1. Ensuring All the Standardized Category Folders Exist...")
        ensure_category_folders(source_dir, CENTRAL_CATEGORIES)
    except Exception as e:
        print(f"An ERROR occurred during setup: {e}")
        return
    
    print("\n2. Phase 1: Standardizing Existing Folders (Renaming/Merging/Conflict Resolution)...")
    standardize_folders(source_dir, CENTRAL_CATEGORIES, changes_log)
    
    print("\n3. Phase 2: Sorting Files and New Items (Adaptive Sub-Categorization & Conflict Resolution)...")
    sort_items(source_dir, CENTRAL_CATEGORIES, changes_log)
    
    print("\n4. Moving Remaining Items to '10_Unsorted'...")
    move_to_unsorted(source_dir, CENTRAL_CATEGORIES, changes_log=changes_log, unsorted_key="10_Unsorted")
    
    # --- PHASE 5 ---
    sort_sub_categories_by_size(source_dir, CENTRAL_CATEGORIES, changes_log)
    
    print("\n--- The Archivist: Operation Complete ---")
    print(f"SUMMARY (Simulated {'Dry Run' if is_dry_run else 'Live'}):")
    print(f"  - Files Moved: {changes_log['files_moved']}")
    print(f"  - Folders Standardized/Organized: {changes_log['folders_standardized']}")
    print(f"  - Sub-folders Sorted by Size: {changes_log['folders_sorted']}")
    print(f"  - Unclassified Items Moved to Unsorted: {changes_log['unclassified_items']}")

if __name__ == "__main__":
    main()