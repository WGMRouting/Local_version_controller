# WGM
# Local Version Controller
# Saves a snapshot of the calling script.
import inspect
from pathlib import Path
from datetime import datetime

def _make_run_dir(base_path: Path):
    """Creates a new timestamped directory inside the base_path."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = base_path / ts
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir

def _write_text(path: Path, content: str):
    """Writes text content to a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
# --- This is the main function you will call ---

def save_snapshot(base_runs_dir: str = None):
    """
    Saves a snapshot of the script that *called* this function.

    Args:
        base_runs_dir (str, optional): 
            - If provided: Saves to this explicit directory.
            - If None (default): Saves to a '_code_snapshots' folder
              in the same directory as the calling script.
    Returns:
        Path: The Path object to the newly created run directory, or None if failed.
    """
    try:
        # Get the file path of the script that CALLED this function
        caller_frame = inspect.stack()[1]
        caller_path_str = caller_frame.filename
        script_to_save = Path(caller_path_str)

        # Check if it's a real file (failsafe for interactive modes)
        if not script_to_save.exists():
            print(f"[INFO] Cannot find script file '{caller_path_str}'. Snapshot skipped.")
            return None

        # --- START: New logic to determine save location ---
        if base_runs_dir:
            # Option 1: User specified an explicit path (e.g., "C:\My_Snapshots")
            final_base_dir = Path(base_runs_dir)
        else:
            # Option 2: Default "local path"
            # Save into a folder named '_code_snapshots' in the script's parent directory
            script_parent_dir = script_to_save.parent
            final_base_dir = script_parent_dir / "_code_snapshots"
        # --- END: New logic ---

        # 1. Create the new timestamped directory
        run_dir = _make_run_dir(final_base_dir)
        
        # 2. Define the name of the snapshot file (use the original script's name)
        snapshot_file_name = script_to_save.name
        source_copy_path = run_dir / snapshot_file_name

        # 3. Read the original script and write it to the snapshot file
        _write_text(source_copy_path, script_to_save.read_text(encoding="utf-8"))
        
        print(f"[INFO] Code snapshot saved to: {source_copy_path}")
        return run_dir

    except Exception as e:
        print(f"[WARN] Could not save code snapshot: {e}")
        return None