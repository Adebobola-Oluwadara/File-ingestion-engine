## Takeaways

1. 
- Absolute path is not recommended if run on a different system or if file path changes
- Keeping all project files under a single parent directory allows relative paths to be resolved consistently.
- This prevents file path errors when scripts are run from different environments.

2. 
- Directories are denoted with a trailing slash eg dir1/
- The last part of a path is the file name, and the extension indicates the file type. eg dir1/app.log 

3. Relative paths
All relative paths are calculated from the CWD
| Relative Path           | Meaning / Use Case                             | Example                                                   |
| ----------------------- | ---------------------------------------------- | --------------------------------------------------------- |
| `"."`                   | Current folder (where the script runs)         | `Path(".")` → current folder                              |
| `".."`                  | Parent folder (one level up)                   | `Path("..")` → folder above current                       |
| `"../.."`               | Two levels up                                  | `Path("../..")` → two folders above                       |
| `"./folder"`            | Subfolder inside current folder                | `Path("./data")` → `data` subfolder                       |
| `"folder"`              | Subfolder inside current folder (no `./`)      | `Path("data")` → same as above                            |
| `"folder/subfolder"`    | Nested subfolders                              | `Path("data/raw")` → `raw` inside `data`                  |
| `"../folder"`           | Subfolder in parent folder                     | `Path("../archive")` → `archive` in parent folder         |
| `"../folder/subfolder"` | Nested subfolders in parent folder             | `Path("../archive/2025")`                                 |
| `"./*.csv"`             | Pattern matching in current folder (with glob) | `root.glob("*.csv")` → all CSVs                           |
| `"folder/**/*.csv"`     | Recursive pattern (subfolders included)        | `root.rglob("*.csv")` → all CSVs in folder and subfolders |

4.
For folder/file manipulation, first think pathlib then os libraries