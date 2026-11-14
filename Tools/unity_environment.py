"""Restore a standard Windows path only in a Unity child process environment."""
import os
from pathlib import Path

CONTRACT_KEYS = ("ALLUSERSPROFILE", "LOCALAPPDATA", "APPDATA", "UPM_CACHE_ROOT",
                 "UPM_USER_CONFIG_FILE", "UPM_GLOBAL_CONFIG_FILE", "UPM_NPM_CACHE_PATH",
                 "UPM_CACHE_PATH", "UPM_GIT_LFS_CACHE_PATH")


def child_environment():
    env = os.environ.copy()
    if os.name == "nt" and not env.get("ALLUSERSPROFILE"):
        program_data = env.get("PROGRAMDATA")
        if not program_data or not Path(program_data).is_dir():
            raise ValueError("Windows ProgramData directory is unavailable")
        env["ALLUSERSPROFILE"] = program_data
    return env


def contract():
    env = child_environment()
    return {key: env.get(key) for key in CONTRACT_KEYS}
