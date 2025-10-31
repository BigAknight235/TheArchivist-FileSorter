# TheArchivist-FileSorter 🗃️

The Archivist is a **robust, multi-phase, and intelligent Python file organizer** designed to bring semantic order to chaotic directories. It sorts files, resolves conflicts, and actively **standardizes entire folder structures** based on a central, keyword-driven configuration.

## ✨ The Five-Phase Innovation

Traditional file sorters are limited to simple file extension matching. The Archivist moves far beyond this by implementing a complete **five-phase organization lifecycle** that guarantees structure, prevents data loss, and improves file navigability.

| Phase | Name | Function & Outcome |
| :--- | :--- | :--- |
| **Phase 1** | **Standardization** | **Cleans up the existing structure.** Renames non-standard, keyword-matching folders (e.g., "old games folder") to the standardized format (`01_Games`) and **intelligently merges** contents if the target folder already exists. |
| **Phase 2** | **Adaptive Deep Sort** | **Classifies and moves loose items.** Matches files and unclassified folders against the central keyword configuration. If a folder matches, its contents are **recursively sorted** into new sub-folders (`03_Images/Camera Roll/Images/`, `03_Images/Camera Roll/Documents/`). |
| **Phase 3** | **Conflict Resolution** | **Prevents data loss.** Automatically renames files with duplicate names (e.g., `document.pdf` becomes `document (1).pdf`) during merging and moving operations. |
| **Phase 4** | **Catch-All Cleanup** | **Ensures a clean finish.** Moves any remaining, unclassified items safely into the final, designated `10_Unsorted` directory. |
| **Phase 5** | **Secondary Sort by Size** | **Improves navigation.** After all organization is complete, the new sub-category folders are automatically **renamed with a numeric prefix** (e.g., `01_`, `02_`) so they are **sorted by size (largest first)** in your file explorer. |

---

## 🚀 Quick Start

### Prerequisites
* **Python 3.x**

### Installation and Run
1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/TheArchivist-FileSorter.git](https://github.com/YOUR_USERNAME/TheArchivist-FileSorter.git)
   cd TheArchivist-FileSorter
   ```
2. Run the script: The script will prompt you for the directory path.

| Mode | Command | Description |
| :--- | :--- | :--- |
| **DRY RUN (Simulation)** | `python archivist_master.py --dry-run` | **HIGHLY RECOMMENDED.** Simulates all 5 phases—moves, renames, merges, and deletions—and prints the expected results to the console **without touching your files.** |
| **LIVE EXECUTION** | `python archivist_master.py` | Executes the full, destructive organization workflow. |

---

## ⚠️ Safety Warning & Limitations

> **A MESSAGE FROM THE CREATOR, AARON DELAHOUSSAYE ⚠️**
>
> **The Archivist performs destructive operations** (moving, renaming, and merging files/folders).
>
> **For safety reasons, you must limit your directories to certain locations in storage.** Please restrict access to only **USB drives, Desktop, Documents, Photos, Videos, Music, and directories that do not contain system files.**
>
> **DO NOT** use The Archivist on your main System Storage (e.g., Windows/System32 folders, root C: drive) or cloud-synced folders like **OneDrive** or **Dropbox**. You could risk messing up your computer system by moving an important file, tool, system, extension, etc. that your system is using. **Always use the `--dry-run` flag first!**

---

## ⚙️ Configuration & Custom Builds

The core logic is driven by the `CENTRAL_CATEGORIES` dictionary within `archivist_master.py`. This single structure defines the entire sorting logic, allowing for easy customization and creation of specialized versions.

### Custom Build Versions

Specialized versions of The Archivist have been created by swapping the core `CENTRAL_CATEGORIES` dictionary to target specific workflows.

| Build Name | Primary Focus | Category Focus |
| :--- | :--- | :--- |
| **Master Archivist** | General Home/Personal Use | Media, Documents, Archives, Games, Projects. |
| **Business Administrator** | Fiscal and Administrative Records | Financial Records, Client/Vendor, Department Admin. |
| **Legal Case Manager** | Case Files and e-Discovery | Pleadings/Discovery, Parties/Witnesses, Exhibits. |
| **Data Scientist/AI** | Data Science Workflow | Raw Data, Processed Data, Model Artifacts, Results/Reports. |
| **Music Artist/DJ** | Audio Production & DJing | DJ Library, Production Stems, Vocals/Samples, Gigs/Events. |
| **Student Archivist** | Academic Files | Current Semester, Course Papers, Code Projects. |
| **Developer's Workbench** | Software Engineering | Source Code, Dependencies, Deployment/Config. |
| **Media Producer** | Photography/Videography | RAW Capture, Selects/Edits, Final Output, Video Source. |

---

## 🛣️ Future Development

Enhancements planned for future versions of The Archivist include:
* Developing a simple graphical user interface (GUI).
* Adding full support for external/network drive paths and remote storage.
* Implementing dynamic category creation (the ability to dynamically create a *new* standardized category at runtime based on recurring file patterns).

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE] file for details. 
# Note: this may Change Later