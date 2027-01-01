#!/usr/bin/env python3
"""Turn design/baseline.json into the LaTeX the book prints.

Every number that appears in the prose is one of the macros written here, so
a figure printed in the book cannot differ from the figure the solver
computes. The same run writes the three verbatim blocks (the solver report,
the input table, the acceleration trade) from the live files.

Usage:  python3 build/make_numbers.py          (write source/*.tex)
        python3 build/make_numbers.py --check  (fail if any file is stale)
"""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


baseline = load("baseline", ROOT / "design" / "baseline.py")
J = json.loads((ROOT / "design" / "baseline.json").read_text(encoding="utf-8"))
I = J["inputs"]


def f0(x):
    return "{:,.0f}".format(x)


def f1(x):
    return "{:,.1f}".format(x)


def f2(x):
    return "{:,.2f}".format(x)


def f3(x):
    return "{:,.3f}".format(x)


NUM = {
    # ---- inputs (the levers) --------------------------------------
    "PayloadKg": f0(I["payload_kg"]),
    "BucketKg": f0(I["bucket_kg"]),
    "ExitV": f0(I["exit_v_ms"]),
    "AccelG": f0(I["accel_g"]),
    "CoilPitch": f1(I["coil_pitch_m"]),
    "CoilMass": f0(I["coil_mass_kg"]),
    "SpinePerM": f0(I["spine_kg_per_m"]),
    "RailPerM": f0(I["rail_kg_per_m"]),
    "BusPerM": f0(I["bus_kg_per_m"]),
    "SegLen": f0(I["segment_length_m"]),
    "SegLenM": f0(I["segment_length_m"]),
    "CatchG": f0(I["catch_decel_g"]),
    "RecovPct": f0(I["catch_recovery_efficiency"] * 100),
    "DrivePct": f0(I["drive_efficiency"] * 100),
    "Cadence": f0(I["cadence_s"]),
    "StarshipT": f0(I["starship_payload_t"]),
    "SolarKw": "%.2f" % I["solar_array_kw_per_m2"],
    "BoltsJoint": f0(I["bolts_per_joint"]),
    "BenchH": f1(I["bench_hours_per_segment"]),
    "LineH": f1(I["line_hours_per_segment"]),
    "CrewN": f0(I["crew_per_team"]),
    "Workday": f0(I["workday_h"]),
    "Lunation": f1(I["lunation_days"]),
    # ---- kinematics ------------------------------------------------
    "Accel": f2(J["acceleration_m_s2"]),
    "TrackKm": f2(J["track_km"]),
    "TrackM": f0(J["track_m"]),
    "Coils": f0(J["coils_accel"]),
    "TimeS": f2(J["time_s"]),
    "CatchKm": f2(J["catch_track_km"]),
    "CatchM": f0(J["catch_track_m"]),
    "MovingKg": f0(J["moving_mass_kg"]),
    "EnergyPayloadGJ": f3(J["energy_payload_GJ"]),
    "PayloadShare": f0(J["payload_share_pct"]),
    "BucketShare": f0(J["bucket_share_pct"]),
    "RecovShare": f0(J["recov_share_of_kinetic_pct"]),
    "CatchAccel": f2(J["catch_accel_m_s2"]),
    "CatchTime": f2(J["catch_time_s"]),
    "CatchPeakMW": f1(J["catch_peak_MW"]),
    "CatchLossGJ": f3(J["catch_loss_GJ"]),
    "CatchLossMW": f1(J["catch_loss_MW"]),
    "RecovTJ": f1(J["recovered_TJ_per_year"]),
    "RecovGWh": f1(J["recovered_GWh_per_year"]),
    "ArrayTJ": f1(J["array_TJ_per_year"]),
    "BucketFrame": f0(J["bucket_frame_kg"]),
    "BucketArm": f0(J["bucket_armature_kg"]),
    "BucketShoe": f0(J["bucket_shoe_kg"]),
    "BucketCradle": f0(J["bucket_cradle_kg"]),
    "BucketRel": f0(J["bucket_release_kg"]),
    "BucketWeightN": f0(J["bucket_weight_N"]),
    "BucketCycle": f2(J["bucket_cycle_s"]),
    "CatchMassT": f0(J["catch_track_mass_t"]),
    "CatchClearS": f2(J["catch_clear_s"]),
    "TurnaroundS": f0(J["turnaround_s"]),
    "ArrayGWh": f1(J["array_GWh_per_year"]),
    "NoRecovRatio": f2(J["no_recovery_ratio"]),
    "PayloadInputShare": f0(J["payload_input_share_pct"]),
    "DriveLossShare": f0(J["drive_loss_share_pct"]),
    "CatchLossShare": f0(J["catch_loss_share_pct"]),
    "BucketSetT": f1(J["bucket_set_t"]),
    "ShoeSetsYr": f0(J["shoe_sets_per_year"]),
    "ShoeLife": f0(I["shoe_life_shots"]),
    "BucketsInService": f0(I["buckets_in_service"]),
    # ---- lunar -----------------------------------------------------
    "Escape": f1(J["v_escape_m_s"]),
    "Vinf": f1(J["v_inf_m_s"]),
    "MoonG": "%.3f" % J["moon_g_m_s2"],
    "EarthRatio": f1(J["earth_track_ratio"]),
    "NightDays": f1(J["night_days"]),
    "NightTJ": f1(J["night_TJ"]),
    # ---- energy and power ------------------------------------------
    "KineticGJ": f3(J["energy_kinetic_GJ"]),
    "BucketGJ": f3(J["energy_bucket_GJ"]),
    "RecovGJ": f3(J["energy_recovered_GJ"]),
    "DriveGJ": f3(J["energy_drive_GJ"]),
    "DriveKWh": f0(J["energy_drive_kWh"]),
    "DriveMJkg": f2(J["energy_drive_MJ_per_kg_payload"]),
    "PavgMW": f2(J["power_avg_MW"]),
    "PpeakMW": f2(J["power_peak_MW"]),
    "PtermMW": f2(J["power_terminal_MW"]),
    "SolarArea": f0(J["solar_m2"]),
    "SolarHa": f2(J["solar_ha"]),
    "BufferGJ": f3(J["buffer_GJ"]),
    "BufferKWh": f0(J["buffer_kWh"]),
    "RechargeS": f1(J["recharge_s"]),
    # ---- throughput and mass ---------------------------------------
    "ShotsDay": f0(J["shots_per_day"]),
    "ShotsYr": f0(J["shots_per_year"]),
    "Tonnage": f0(J["throughput_t_per_year"]),
    "KgPerM": f0(J["kg_per_m"]),
    "StructKgM": f0(J["structure_kg_per_m"]),
    "SegAccel": f0(J["segments_accel"]),
    "SegCatch": f0(J["segments_catch"]),
    "SegTotal": f0(J["segments_total"]),
    "SegMassT": f2(J["segment_mass_t"]),
    "TrackMassT": f0(J["track_mass_t"]),
    "Loads": f1(J["starship_flights"]),
    "SegPerLoad": f0(J["segments_per_load"]),
    "Payback": f1(J["payback_days"]),
    # ---- one segment -------------------------------------------------
    "SegCoils": f0(J["seg_coils"]),
    "SegCoilKg": f0(J["seg_coil_kg"]),
    "SegSpineKg": f0(J["seg_spine_kg"]),
    "SegRailKg": f0(J["seg_rail_kg"]),
    "SegBusKg": f0(J["seg_bus_kg"]),
    "SegWeightKN": "%.2f" % (J["seg_weight_N"] / 1000.0),
    # ---- assembly ------------------------------------------------------
    "Joints": f0(J["joints"]),
    "Bolts": f0(J["bolts"]),
    "CrewHours": f0(J["crew_hours"]),
    "BenchDays": f0(J["bench_days"]),
    "LineDays": f0(J["line_days"]),
    "FourBenchDays": f0(J["bench_days_four"]),
    "SlowDays": f0(J["team_days_slow"]),
    "BenchWeeks": f1(J["team_weeks"]),
}

lines = ["% Generated by build/make_numbers.py from design/baseline.json.",
         "% Do not edit. Run the solver, then this script.", ""]
for k, v in NUM.items():
    lines.append("\\newcommand{\\n%s}{%s}" % (k, v))
numbers_tex = "\n".join(lines) + "\n"

# the acceleration trade, from the solver, with the baseline row marked
rows = baseline.sensitivity(baseline.Inputs())
sens = []
for g, km, t, pmw, tt, fl in rows:
    weight = "\\bfseries " if abs(g - I["accel_g"]) < 0.5 else ""
    sens.append("%s%.0f & %s%.2f & %s%.2f & %s%s & %s%s & %s%.1f \\\\" % (
        weight, g, weight, km, weight, t, weight, f0(pmw), weight, f0(tt), weight, fl))
# the closing rule is written here rather than in the chapter, because a
# \bottomrule immediately after an \input is not at the start of a row
sens_tex = ("% Generated by build/make_numbers.py from design/baseline.py.\n"
            + "\n".join(sens) + "\n\\bottomrule\n")

# the solver's own report, verbatim
out = baseline.solve(baseline.Inputs())
report = baseline.report(out, rows)
solver_tex = (
    "\\par\\vspace{8pt}\\noindent{\\ttfamily\\bfseries\\fontsize{7.4}{9}\\selectfont"
    "\\color{accent}\\$ python3 design/baseline.py}\\par\n"
    "\\vspace{3pt}\\noindent{\\color{accentdim}\\rule{\\textwidth}{0.4pt}}\\par\\vspace{3pt}\n"
    "\\begin{outblock}\n" + report + "\n\\end{outblock}\n"
    "\\par\\vspace{2pt}\\noindent{\\color{accentdim}\\rule{\\textwidth}{0.4pt}}\\par\\vspace{8pt}\n"
)

# the input block, read out of the solver so it cannot drift from it
src = (ROOT / "design" / "baseline.py").read_text(encoding="utf-8").splitlines()
start = next(k for k, l in enumerate(src) if l.startswith("class Inputs"))
end = next(k for k, l in enumerate(src) if l.startswith("def solve"))
excerpt = "\n".join(src[start:end]).rstrip()
inputs_tex = (
    "\\par\\vspace{8pt}\\noindent{\\ttfamily\\bfseries\\fontsize{7.4}{9}\\selectfont"
    "\\color{accent}design/baseline.py --- class Inputs}\\par\n"
    "\\vspace{3pt}\\noindent{\\color{accentdim}\\rule{\\textwidth}{0.4pt}}\\par\\vspace{3pt}\n"
    "\\begin{outblock}\n" + excerpt + "\n\\end{outblock}\n"
    "\\par\\vspace{2pt}\\noindent{\\color{accentdim}\\rule{\\textwidth}{0.4pt}}\\par\\vspace{8pt}\n"
)

FILES = {
    "numbers.tex": numbers_tex,
    "sensitivity.tex": sens_tex,
    "solverout.tex": solver_tex,
    "inputsout.tex": inputs_tex,
}

check = "--check" in sys.argv
stale = []
for name, text in FILES.items():
    path = SRC / name
    if check:
        current = path.read_text(encoding="utf-8") if path.exists() else ""
        if current != text:
            stale.append(name)
    else:
        path.write_text(text, encoding="utf-8")

if check:
    if stale:
        print("STALE: " + ", ".join(stale) + " --- run build/make_numbers.py")
        sys.exit(1)
    print("numbers match the solver (%d macros)" % len(NUM))
else:
    print("wrote %d macros and 3 blocks to source/" % len(NUM))
