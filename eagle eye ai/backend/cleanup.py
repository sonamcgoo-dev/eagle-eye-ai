"""
AI Eagle Eye - Cleanup & Maintenance Script
Remove old recordings, logs, and temporary files
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import shutil


def get_folder_size(folder: Path) -> int:
    """Get folder size in bytes"""
    total = 0
    try:
        for f in folder.rglob("*"):
            if f.is_file():
                total += f.stat().st_size
    except:
        pass
    return total


def format_size(size_bytes: int) -> str:
    """Format size for display"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def cleanup_recordings(storage_path: Path, retention_days: int = 7):
    """Delete old recordings"""
    recordings_dir = storage_path / "recordings"
    
    if not recordings_dir.exists():
        return 0, 0
    
    cutoff = datetime.now() - timedelta(days=retention_days)
    deleted_count = 0
    deleted_size = 0
    
    for f in recordings_dir.rglob("*.mp4"):
        try:
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if mtime < cutoff:
                size = f.stat().st_size
                f.unlink()
                deleted_count += 1
                deleted_size += size
        except Exception as e:
            print(f"Error deleting {f}: {e}")
    
    return deleted_count, deleted_size


def cleanup_snapshots(storage_path: Path, retention_days: int = 7):
    """Delete old snapshots"""
    snapshots_dir = storage_path / "snapshots"
    
    if not snapshots_dir.exists():
        return 0, 0
    
    cutoff = datetime.now() - timedelta(days=retention_days)
    deleted_count = 0
    deleted_size = 0
    
    for f in snapshots_dir.rglob("*"):
        if f.suffix.lower() in [".jpg", ".png"]:
            try:
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                if mtime < cutoff:
                    size = f.stat().st_size
                    f.unlink()
                    deleted_count += 1
                    deleted_size += size
            except Exception as e:
                print(f"Error deleting {f}: {e}")
    
    return deleted_count, deleted_size


def cleanup_logs(storage_path: Path, retention_days: int = 3):
    """Delete old logs"""
    logs_dir = storage_path / "logs"
    
    if not logs_dir.exists():
        return 0, 0
    
    cutoff = datetime.now() - timedelta(days=retention_days)
    deleted_count = 0
    deleted_size = 0
    
    for f in logs_dir.glob("*.log"):
        try:
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if mtime < cutoff:
                size = f.stat().st_size
                f.unlink()
                deleted_count += 1
                deleted_size += size
        except Exception as e:
            print(f"Error deleting {f}: {e}")
    
    return deleted_count, deleted_size


def cleanup_temp():
    """Delete temporary files"""
    temp_dirs = [
        Path(os.environ.get("TEMP", "")),
        Path(os.environ.get("TMP", "")),
    ]
    
    deleted_count = 0
    deleted_size = 0
    
    for temp_dir in temp_dirs:
        if not temp_dir.exists():
            continue
        
        for f in temp_dir.glob("ai_eagle_eye_*"):
            try:
                if f.is_file():
                    size = f.stat().st_size
                    f.unlink()
                    deleted_count += 1
                    deleted_size += size
            except:
                pass
    
    return deleted_count, deleted_size


def run_cleanup(storage_path: Path, retention_days: int = 7, dry_run: bool = False):
    """Run full cleanup"""
    print("=" * 60)
    print("🦅 AI Eagle Eye - Cleanup Utility")
    print("=" * 60)
    print()
    
    # Current sizes
    print("Current storage usage:")
    print(f"  Recordings: {format_size(get_folder_size(storage_path / 'recordings'))}")
    print(f"  Snapshots:  {format_size(get_folder_size(storage_path / 'snapshots'))}")
    print(f"  Logs:       {format_size(get_folder_size(storage_path / 'logs'))}")
    print()
    
    if dry_run:
        print("DRY RUN - No files will be deleted")
        print()
    
    # Cleanup
    print(f"Cleaning up (retention: {retention_days} days)...")
    print()
    
    # Recordings
    rec_count, rec_size = cleanup_recordings(storage_path, retention_days)
    if not dry_run:
        print(f"✓ Recordings: {rec_count} files ({format_size(rec_size)})")
    else:
        print(f"  Recordings: ~{rec_count} files (~{format_size(rec_size)})")
    
    # Snapshots
    snap_count, snap_size = cleanup_snapshots(storage_path, retention_days)
    if not dry_run:
        print(f"✓ Snapshots:  {snap_count} files ({format_size(snap_size)})")
    else:
        print(f"  Snapshots:  ~{snap_count} files (~{format_size(snap_size)})")
    
    # Logs
    log_count, log_size = cleanup_logs(storage_path, 3)
    if not dry_run:
        print(f"✓ Logs:       {log_count} files ({format_size(log_size)})")
    else:
        print(f"  Logs:       ~{log_count} files (~{format_size(log_size)})")
    
    # Temp
    temp_count, temp_size = cleanup_temp()
    if not dry_run:
        print(f"✓ Temp:       {temp_count} files ({format_size(temp_size)})")
    else:
        print(f"  Temp:       ~{temp_count} files (~{format_size(temp_size)})")
    
    print()
    
    # Final sizes
    print("Storage after cleanup:")
    print(f"  Recordings: {format_size(get_folder_size(storage_path / 'recordings'))}")
    print(f"  Snapshots:  {format_size(get_folder_size(storage_path / 'snapshots'))}")
    print(f"  Logs:       {format_size(get_folder_size(storage_path / 'logs'))}")
    print()
    
    # Summary
    total_deleted = rec_size + snap_size + log_size + temp_size
    print(f"Total freed: {format_size(total_deleted)}")
    print()
    print("=" * 60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Eagle Eye Cleanup")
    parser.add_argument(
        "--retention",
        type=int,
        default=7,
        help="Retention days (default: 7)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be deleted without deleting"
    )
    parser.add_argument(
        "--path",
        type=str,
        default="./storage",
        help="Storage path"
    )
    
    args = parser.parse_args()
    
    storage = Path(args.path)
    
    if not storage.exists():
        print(f"Error: Storage path not found: {storage}")
        sys.exit(1)
    
    run_cleanup(storage, args.retention, args.dry_run)
