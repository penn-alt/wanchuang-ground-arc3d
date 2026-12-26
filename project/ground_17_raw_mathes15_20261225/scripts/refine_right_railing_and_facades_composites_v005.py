"""Refine railing density/material, terrace finishes and the two target building facades."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from toolkit.runtime import RunLog, write_new_json


RUN = Path(__file__).resolve().parents[1]


def box(ident: str, size: list[float], at: list[float], color: list[float], roughness: float = 0.6) -> dict:
    return {"id": ident, "shape": "box", "size_m": size, "at_m": at, "color": color, "roughness": roughness}


def replace_part(parts: list[dict], part_id: str, replacement: dict | None) -> dict[str, dict]:
    if replacement is None:
        parts[:] = [p for p in parts if p["id"] != part_id]
    else:
        for i, p in enumerate(parts):
            if p["id"] == part_id:
                parts[i] = replacement
                break
        else:
            parts.append(replacement)
    return {p["id"]: p for p in parts}


def main() -> None:
    log = RunLog(str(RUN / "logs/main_logs.txt"), "scripts/refine_right_railing_and_facades_composites_v005.py")
    data = copy.deepcopy(json.loads((RUN / "derived/composites/composites_v004.json").read_text()))
    objects = {obj["id"]: obj for obj in data["objects"]}

    # Right foreground building: five larger bays, lighter reflective glass and softer pink panels.
    facade = objects["Building_RightAtriumFacade"]
    parts = facade["parts"]
    by_id = {p["id"]: p for p in parts}
    bay = 18.4 / 5.0
    by_id["panel_grid"].update({"size_m": [bay - 0.07, 0.16, 8.85], "at_m": [bay / 2, 0.10, 0.0],
                                "repeat": {"along": 5, "step_m": [bay, 0.0, 0.0]}})
    by_id["lower_glazing"].update({"size_m": [2.55, 0.08, 2.45], "at_m": [bay / 2, 0.24, 1.95],
                                   "color": [0.25, 0.30, 0.30], "roughness": 0.16,
                                   "repeat": {"along": 5, "step_m": [bay, 0.0, 0.0]}})
    by_id["upper_glazing"].update({"size_m": [2.55, 0.08, 2.40], "at_m": [bay / 2, 0.24, 5.40],
                                   "color": [0.25, 0.30, 0.30], "roughness": 0.16,
                                   "repeat": {"along": 5, "step_m": [bay, 0.0, 0.0]}})
    by_id["panel_joints"].update({"repeat": {"along": 6, "step_m": [bay, 0.0, 0.0]}})
    by_id["pink_near_upper"].update({"size_m": [1.62, 0.055, 1.92], "at_m": [1.72, 0.31, 5.35],
                                      "color": [0.70, 0.30, 0.43]})
    by_id["pink_mid_lower"].update({"size_m": [1.34, 0.055, 1.66], "at_m": [bay * 3.0, 0.31, 2.33],
                                     "color": [0.70, 0.30, 0.43]})
    by_id["pink_mid_upper"].update({"size_m": [1.34, 0.055, 1.72], "at_m": [bay * 3.0, 0.31, 5.20],
                                     "color": [0.70, 0.30, 0.43]})
    by_id["teal_pane"].update({"size_m": [1.62, 0.055, 2.18], "at_m": [bay * 1.48, 0.31, 5.50],
                                "color": [0.13, 0.27, 0.26], "roughness": 0.18})
    by_id["louver_back"]["at_m"][0] = bay * 3.45
    by_id["louver_slats"]["at_m"][0] = bay * 3.45
    facade["evidence"]["shape"]["source"] = (
        "Frames 3-9: five broad off-white panels per level, light sky-reflecting glazing, a louver bank, three desaturated pink panels and small blue/yellow notices."
    )

    # Railing: thin, dense, weathered brown-gray bars; brighter stainless return at the near end.
    railing = objects["RightBuilding_Railing"]
    parts = railing["parts"]
    by_id = {p["id"]: p for p in parts}
    rail_color = [0.155, 0.135, 0.105]
    silver = [0.42, 0.44, 0.42]
    by_id["road_top_rail"].update({"size_m": [20.25, 0.072, 0.072], "color": rail_color, "roughness": 0.48})
    by_id["road_bottom_rail"].update({"size_m": [20.25, 0.055, 0.055], "color": rail_color, "roughness": 0.52})
    by_id["road_bars"].update({"size_m": [0.028, 0.028, 0.86], "at_m": [0.26, 0.020, 1.78],
                                "color": [0.17, 0.145, 0.11], "roughness": 0.55})
    # Interleaved second row gives an 0.16 m bar pitch without exceeding the 64-copy repeat limit.
    offset_part = copy.deepcopy(by_id["road_bars"])
    offset_part.update({"id": "road_bars_interleaved", "at_m": [0.4175, 0.020, 1.7698]})
    if not any(p["id"] == "road_bars_interleaved" for p in parts):
        parts.append(offset_part)
    by_id = {p["id"]: p for p in parts}
    by_id["road_posts"].update({"color": [0.14, 0.12, 0.095], "roughness": 0.48})
    for ident in ("return_top_rail", "return_bottom_rail", "return_posts", "return_end_panel"):
        by_id[ident].update({"color": silver, "roughness": 0.28})
    by_id["return_bars"].update({"size_m": [0.032, 0.032, 0.82], "color": silver, "roughness": 0.30,
                                  "repeat": {"along": 27, "step_m": [0.0, -0.165, 0.0]}})
    for part in parts:
        if part["id"].startswith("chain_link"):
            part.update({"color": silver, "roughness": 0.28})
    railing["evidence"]["shape"]["source"] = (
        "Frame 3-9 review: thin brown-gray bars at about 0.16 m pitch, weathered dark rails and a bright stainless return/chain at the near end."
    )

    # Terrace concrete, wet cap and rust plates: darker, less saturated, and closer to their measured sizes.
    terrace = objects["RightBuilding_Terrace"]
    parts = terrace["parts"]
    by_id = {p["id"]: p for p in parts}
    for part in parts:
        if part["id"].startswith("terrace_step"):
            part.update({"color": [0.095, 0.10, 0.09], "roughness": 0.92,
                         "texture": {"variation": 0.72, "bump": 0.55, "scale_m": 0.72}})
        elif part["id"].startswith("terrace_cap"):
            part.update({"color": [0.135, 0.14, 0.13], "roughness": 0.48,
                         "texture": {"variation": 0.48, "bump": 0.25, "scale_m": 0.55}})
    by_id["terrace_end_wall"].update({"color": [0.085, 0.09, 0.08], "roughness": 0.94})
    by_id["rust_plate_near"].update({"size_m": [3.55, 0.10, 0.58], "at_m": [3.25, 0.09, 0.48],
                                      "color": [0.115, 0.038, 0.019], "roughness": 0.95,
                                      "texture": {"variation": 0.62, "bump": 0.4, "scale_m": 0.12}})
    by_id["rust_ribs_near"].update({"size_m": [0.035, 0.04, 0.54], "at_m": [3.35, 0.14, 0.50],
                                     "color": [0.055, 0.022, 0.014], "repeat": {"along": 24, "step_m": [0.14, 0.0, 0.0]}})
    by_id["rust_plate_mid"].update({"size_m": [1.75, 0.10, 0.46], "at_m": [9.30, 0.09, 0.45],
                                     "color": [0.10, 0.035, 0.019], "roughness": 0.95,
                                     "texture": {"variation": 0.66, "bump": 0.4, "scale_m": 0.11}})
    by_id["rust_ribs_mid"].update({"size_m": [0.032, 0.04, 0.43], "at_m": [9.38, 0.14, 0.47],
                                    "color": [0.05, 0.022, 0.014], "repeat": {"along": 12, "step_m": [0.14, 0.0, 0.0]}})

    # Forward main building: beige-gray panels, pale frames, irregular glazing and light turquoise infill.
    forward = objects["Building_ForwardMainFacade"]
    parts = forward["parts"]
    by_id = {p["id"]: p for p in parts}
    base = [0.43, 0.42, 0.37]
    frame_color = [0.52, 0.52, 0.48]
    glass = [0.115, 0.15, 0.16]
    teal = [0.15, 0.33, 0.31]
    by_id["forward_panel_grid"].update({"color": base})
    by_id["forward_vertical_frames"].update({"color": frame_color})
    for ident in ("forward_floor_1_frame", "forward_floor_2_frame", "forward_floor_3_frame", "forward_floor_4_frame"):
        by_id[ident].update({"color": frame_color})
    bw = 11.0 / 5.0
    # Replace repeated window rows with an irregular pattern of individual bays.
    for ident in ("forward_glass_row_0", "forward_glass_row_1", "forward_glass_row_2", "forward_glass_row_3"):
        by_id[ident].update({"color": glass, "roughness": 0.20, "size_m": [1.46, 0.075, 2.18]})
        by_id[ident].pop("repeat", None)
    by_id["forward_glass_row_0"]["at_m"] = [bw * 0.5, 0.27, 1.15]
    by_id["forward_glass_row_1"]["at_m"] = [bw * 1.5, 0.27, 4.35]
    by_id["forward_glass_row_2"]["at_m"] = [bw * 2.5, 0.27, 7.45]
    by_id["forward_glass_row_3"]["at_m"] = [bw * 3.5, 0.27, 10.55]
    pattern = {
        "extra_0": [bw * 2.5, 1.15, 1.46, 2.18], "extra_1": [bw * 4.5, 1.15, 1.46, 2.18],
        "extra_2": [bw * 3.5, 4.35, 1.46, 2.18], "extra_3": [bw * 4.5, 4.35, 1.46, 2.18],
        "extra_4": [bw * 0.5, 7.45, 1.46, 2.18], "extra_5": [bw * 4.5, 7.45, 1.46, 2.18],
        "extra_6": [bw * 0.5, 10.55, 1.46, 2.18], "extra_7": [bw * 1.5, 10.55, 1.46, 2.18],
        "extra_8": [bw * 4.5, 10.55, 1.46, 2.18],
        "tall_0": [bw * 1.5, 1.15, 1.38, 5.60],
        "tall_1": [bw * 3.5, 4.35, 1.38, 5.60],
    }
    for ident, (x, z, width, height) in pattern.items():
        replacement = box(f"forward_glass_{ident}", [width, 0.075, height], [x, 0.27, z], glass, 0.20)
        replace_part(parts, f"forward_glass_{ident}", replacement)
    by_id = {p["id"]: p for p in parts}
    for ident in ("forward_solid_infill_0", "forward_solid_infill_1", "forward_solid_infill_2"):
        by_id[ident].update({"color": base, "roughness": 0.48})
    for ident in ("forward_teal_0", "forward_teal_1", "forward_teal_2"):
        by_id[ident].update({"color": teal, "roughness": 0.18})
    # Keep the overlay above the newly darkened building wall and lower the top band to match it.
    by_id["forward_roof_band"].update({"color": [0.30, 0.30, 0.27], "roughness": 0.64})
    forward["evidence"]["shape"]["source"] = (
        "Frames 0-12: beige-gray panels, pale structural frames, irregular two-storey and single-storey glazing, and turquoise infill panes rather than a uniform dark window grid."
    )

    out = RUN / "derived/composites/composites_v005.json"
    write_new_json(out, data)
    log("specs", "right_railing_and_facades_refined", output=str(out), right_building_bays=5,
        railing_bar_pitch_m=0.1575, railing_bar_count=128, terrace_colors="dark wet concrete / muted rust",
        forward_facade="irregular glazing")
    print(json.dumps({"out": str(out.relative_to(RUN)), "railing_visible_bars": 128}, indent=2))


if __name__ == "__main__":
    main()
