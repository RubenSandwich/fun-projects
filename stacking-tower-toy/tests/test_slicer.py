"""Strict OrcaSlicer support checks for printable STL components."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
MODEL_DIR = PROJECT_DIR / "models"
ASSEMBLED_REFERENCE = "stacking_tower_toy_assembled.stl"


def find_orcaslicer() -> Path | None:
    """Find OrcaSlicer from an override, PATH, or common install location.

    Returns:
        The executable path, or ``None`` if OrcaSlicer is unavailable.

    Raises:
        FileNotFoundError: If ``ORCASLICER_CLI`` names a missing executable.
    """
    configured_path = os.environ.get("ORCASLICER_CLI")
    if configured_path:
        executable = Path(configured_path).expanduser()
        if not executable.is_file() or (
            os.name != "nt" and not os.access(executable, os.X_OK)
        ):
            raise FileNotFoundError(f"ORCASLICER_CLI does not exist: {executable}")
        return executable

    for command in (
        "orca-slicer",
        "orca-slicer.exe",
        "OrcaSlicer",
        "OrcaSlicer.exe",
    ):
        executable = shutil.which(command)
        if executable:
            return Path(executable)

    candidates = [
        Path("/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"),
        Path.home() / "Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer",
    ]
    if platform.system() == "Windows":
        program_files = Path(os.environ.get("ProgramFiles", "C:/Program Files"))
        local_app_data = Path(
            os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")
        )
        candidates.extend(
            (
                program_files / "OrcaSlicer" / "OrcaSlicer.exe",
                local_app_data / "Programs/OrcaSlicer/OrcaSlicer.exe",
            )
        )
    else:
        candidates.extend(
            (
                Path("/opt/OrcaSlicer/OrcaSlicer"),
                Path.home() / ".local/bin/orca-slicer",
                Path.home() / "Applications/OrcaSlicer.AppImage",
            )
        )

    return next((path for path in candidates if path.is_file()), None)


def find_orca_data_directory() -> Path | None:
    """Locate OrcaSlicer's user profile directory for machine settings.

    Returns:
        The existing profile directory, or ``None`` if none is found.
    """
    configured_path = os.environ.get("ORCASLICER_DATADIR")
    if configured_path:
        profile_dir = Path(configured_path).expanduser()
        if not profile_dir.is_dir():
            raise FileNotFoundError(
                f"ORCASLICER_DATADIR does not exist: {profile_dir}"
            )
        return profile_dir

    operating_system = platform.system()
    if operating_system == "Darwin":
        profile_dir = Path.home() / "Library/Application Support/OrcaSlicer"
    elif operating_system == "Windows":
        app_data = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        profile_dir = app_data / "OrcaSlicer"
    else:
        config_home = Path(
            os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")
        )
        profile_dir = config_home / "OrcaSlicer"

    return profile_dir if profile_dir.is_dir() else None


def export_validation_profiles(
    executable: Path,
    data_directory: Path | None,
    temporary_directory: Path,
) -> tuple[Path, Path]:
    """Create temporary OrcaSlicer process and generic PETG presets.

    Args:
        executable: OrcaSlicer executable.
        data_directory: User profile directory, if available.
        temporary_directory: Directory for generated validation presets.

    Returns:
        Paths to the process and PETG filament preset files.
    """
    datadir_args = (
        ["--datadir", str(data_directory)] if data_directory is not None else []
    )
    process_path = temporary_directory / "tower-validation-process.json"
    export_log = temporary_directory / "export-settings.log"
    subprocess.run(
        [
            str(executable),
            *datadir_args,
            "--logfile",
            str(export_log),
            "--export-settings",
            str(process_path),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    process_settings = json.loads(process_path.read_text(encoding="utf-8"))
    process_settings.update(
        {
            "from": "User",
            "type": "process",
            "name": "Tower PETG no-support validation",
            "print_settings_id": "Tower PETG no-support validation",
            "support_type": "normal(auto)",
            "filament_type": ["PETG"],
            "filament_settings_id": ["Generic PETG validation"],
            "filament_vendor": ["Generic"],
            "filament_max_volumetric_speed": ["25"],
            "nozzle_temperature": ["255"],
            "nozzle_temperature_initial_layer": ["255"],
            "nozzle_temperature_range_low": ["220"],
            "nozzle_temperature_range_high": ["260"],
            "hot_plate_temp": ["80"],
            "hot_plate_temp_initial_layer": ["80"],
            "textured_plate_temp": ["80"],
            "textured_plate_temp_initial_layer": ["80"],
            "layer_change_gcode": "G92 E0",
        }
    )
    process_path.write_text(
        json.dumps(process_settings, indent=2),
        encoding="utf-8",
    )

    filament_path = temporary_directory / "tower-validation-petg.json"
    filament_settings = {
        "type": "filament",
        "from": "User",
        "name": "Generic PETG validation",
        "instantiation": "true",
        "filament_settings_id": ["Generic PETG validation"],
        "filament_type": ["PETG"],
        "filament_vendor": ["Generic"],
        "filament_diameter": ["1.75"],
        "filament_max_volumetric_speed": ["25"],
        "nozzle_temperature": ["255"],
        "nozzle_temperature_initial_layer": ["255"],
        "nozzle_temperature_range_low": ["220"],
        "nozzle_temperature_range_high": ["260"],
        "hot_plate_temp": ["80"],
        "hot_plate_temp_initial_layer": ["80"],
        "textured_plate_temp": ["80"],
        "textured_plate_temp_initial_layer": ["80"],
    }
    filament_path.write_text(
        json.dumps(filament_settings, indent=2),
        encoding="utf-8",
    )
    return process_path, filament_path


class OrcaSlicerNoSupportTests(unittest.TestCase):
    """Check each standalone model with supports disabled in OrcaSlicer."""

    def test_individual_models_slice_without_supports(self) -> None:
        """Strict-slice all parts and dowels, excluding the assembly reference."""
        executable = find_orcaslicer()
        if executable is None:
            self.skipTest(
                "OrcaSlicer CLI not found; install OrcaSlicer or set ORCASLICER_CLI"
            )

        model_paths = sorted(
            path
            for path in MODEL_DIR.glob("*.stl")
            if path.name != ASSEMBLED_REFERENCE
        )
        self.assertTrue(model_paths, "No individual STL models were found")

        data_directory = find_orca_data_directory()
        with tempfile.TemporaryDirectory(prefix="stacking-tower-toy-slicer-") as temp:
            temp_dir = Path(temp)
            process_path, filament_path = export_validation_profiles(
                executable,
                data_directory,
                temp_dir,
            )
            for model_path in model_paths:
                with self.subTest(model=model_path.name):
                    output_dir = temp_dir / "slices" / model_path.stem
                    output_dir.mkdir(parents=True, exist_ok=True)
                    datadir_args = (
                        ["--datadir", str(data_directory)]
                        if data_directory is not None
                        else []
                    )
                    slicer_log = output_dir / "orcaslicer.log"
                    result = subprocess.run(
                        [
                            str(executable),
                            *datadir_args,
                            "--logfile",
                            str(slicer_log),
                            "--load-settings",
                            str(process_path),
                            "--load-filaments",
                            str(filament_path),
                            "--nozzle-diameter=0.6",
                            "--layer-height=0.18",
                            "--initial-layer-print-height=0.18",
                            "--enable-support=0",
                            "--printable-height=400",
                            "--orient",
                            "0",
                            "--arrange",
                            "1",
                            "--slice",
                            "0",
                            "--strict",
                            "--outputdir",
                            str(output_dir),
                            str(model_path),
                        ],
                        check=False,
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                    )
                    self.assertEqual(
                        result.returncode,
                        0,
                        f"OrcaSlicer failed for {model_path.name}:\n"
                        f"{result.stdout}\n{result.stderr}",
                    )

                    gcode_paths = list(output_dir.glob("*.gcode"))
                    self.assertTrue(
                        gcode_paths,
                        f"OrcaSlicer produced no G-code for {model_path.name}",
                    )
                    gcode = gcode_paths[0].read_text(
                        encoding="utf-8",
                        errors="replace",
                    )
                    for expected in (
                        "; filament_type = PETG",
                        "; nozzle_diameter = 0.6",
                        "; layer_height = 0.18",
                        "; initial_layer_print_height = 0.18",
                        "; enable_support = 0",
                    ):
                        self.assertIn(expected, gcode, model_path.name)
                    self.assertNotIn(";TYPE:Support", gcode, model_path.name)


if __name__ == "__main__":
    unittest.main()
