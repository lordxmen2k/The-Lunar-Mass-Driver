#!/usr/bin/env python3
"""Baseline solver for ST-1, the reference satellite thrower.

The machine this book builds: a lunar-surface electromagnetic launcher that
throws a 200 kg satellite at 2.4 km/s (lunar escape is 2.38 km/s) from a
14.7 km track at 20 g, one shot every 90 seconds.

Every number printed in the book that comes from this solver can be
reproduced from the inputs below. Inputs marked [assumed] are this book's
first-order assumptions and are replaced by the kit that owns them; inputs
marked [study] come from the 1977-78 MIT mass-driver work and the 1977 NASA
Ames summer study.

Usage:  python3 design/baseline.py            (report)
        python3 design/baseline.py --json     (machine-readable)
"""
import json
import math
import pathlib
import sys
from dataclasses import asdict, dataclass

G = 9.80665
HERE = pathlib.Path(__file__).resolve().parent


@dataclass
class Inputs:
    # --- payload and trajectory -------------------------------------
    payload_kg: float = 200.0          # one satellite per shot [assumed]
    bucket_kg: float = 400.0           # carrier, recovered after separation [study]
    exit_v_ms: float = 2400.0          # lunar escape 2376 m/s + steering margin [study]
    accel_g: float = 20.0              # payload limit [assumed]
    # --- bucket (KIT 20) ---------------------------------------------
    bucket_frame_kg: float = 180.0     # carrier frame, aluminium alloy [assumed]
    bucket_armature_kg: float = 120.0  # copper armature plates and backing [assumed]
    bucket_shoe_kg: float = 40.0       # ceramic guide shoes, both sides [assumed]
    bucket_cradle_kg: float = 40.0     # payload cradle, clamps, separation face [assumed]
    bucket_release_kg: float = 20.0    # release pin, spring, trigger [assumed]
    buckets_in_service: float = 3.0    # buckets built and cycling [assumed]
    shoe_life_shots: float = 3000.0    # shots per set of ceramic shoes [assumed]
    # --- track -------------------------------------------------------
    coil_pitch_m: float = 1.0          # one coil unit per metre [assumed]
    coil_mass_kg: float = 90.0         # copper, iron, switch, casing per coil unit [assumed]
    spine_kg_per_m: float = 20.0       # truss spine, end flanges included [assumed]
    rail_kg_per_m: float = 6.0         # ceramic-faced guide rail [assumed]
    bus_kg_per_m: float = 4.0          # bus bar and tap [assumed]
    segment_length_m: float = 12.0     # one launch-vehicle bay length [assumed]
    catch_decel_g: float = 50.0        # bucket deceleration after payload release [assumed]
    catch_recovery_efficiency: float = 0.70
    drive_efficiency: float = 0.65     # electrical to kinetic, pulse-forming network included
    # --- operations --------------------------------------------------
    cadence_s: float = 90.0            # one shot every 90 s
    starship_payload_t: float = 100.0  # tonnes delivered to the lunar surface [assumed]
    solar_array_kw_per_m2: float = 0.35  # array output on the lunar surface [assumed]
    # --- assembly (KIT 70) -------------------------------------------
    bolts_per_joint: float = 24.0      # flange bolts per segment joint [assumed]
    bench_hours_per_segment: float = 1.0  # coils, rail, bus bar on the bench [assumed]
    line_hours_per_segment: float = 0.5   # lift, set, bolt, continuity check [assumed]
    crew_per_team: float = 2.0         # crew on a bench or a line team [assumed]
    workday_h: float = 6.0             # productive hours per lunar working day [assumed]
    bench_crews: float = 1.0           # bench teams working in parallel [assumed]
    # --- lunar constants [study] -------------------------------------
    moon_radius_m: float = 1737.4e3
    moon_gm: float = 4.9048695e12
    lunation_days: float = 29.53
    earth_escape_v_ms: float = 11186.0   # for the launch-site comparison only


def solve(i: Inputs) -> dict:
    a = i.accel_g * G
    v = i.exit_v_ms
    moving = i.payload_kg + i.bucket_kg
    track = v * v / (2 * a)
    t_accel = v / a
    catch = v * v / (2 * i.catch_decel_g * G)
    e_kin = 0.5 * moving * v * v
    e_bucket = 0.5 * i.bucket_kg * v * v
    e_recovered = e_bucket * i.catch_recovery_efficiency
    e_drive = (e_kin - e_recovered) / i.drive_efficiency
    p_avg = e_drive / i.cadence_s
    p_peak = e_drive / t_accel
    p_terminal = (moving * a) * v
    shots_per_year = 365.25 * 86400 / i.cadence_s
    throughput_t = i.payload_kg * shots_per_year / 1000.0
    solar_m2 = p_avg / (i.solar_array_kw_per_m2 * 1000.0)
    struct = i.spine_kg_per_m + i.rail_kg_per_m + i.bus_kg_per_m
    kg_per_m = i.coil_mass_kg / i.coil_pitch_m + struct
    accel_segments = math.ceil(track / i.segment_length_m)
    catch_segments = math.ceil(catch / i.segment_length_m)
    seg_mass = kg_per_m * i.segment_length_m
    seg_coils = i.segment_length_m / i.coil_pitch_m
    track_t = (accel_segments + catch_segments) * seg_mass / 1000.0
    flights = track_t / i.starship_payload_t

    # lunar escape and the hyperbolic excess the baseline leaves behind
    v_esc = math.sqrt(2.0 * i.moon_gm / i.moon_radius_m)
    v_inf = math.sqrt(max(v * v - v_esc * v_esc, 0.0))
    g_moon = i.moon_gm / (i.moon_radius_m ** 2)
    night_days = i.lunation_days / 2.0
    # one night of average-power demand that the array cannot supply
    night_tj = p_avg * night_days * 86400.0 / 1e12
    # the track repays its own delivered mass in this many days of full rate
    payback_days = (track_t * 1000.0) / (throughput_t * 1000.0 / 365.25)

    # the shot buffer: the array is sized to average power, so the bank has
    # to carry the shot and refill between shots.
    e_shot_from_array = p_avg * t_accel
    buffer = e_drive - e_shot_from_array
    recharge = buffer / p_avg

    # bucket and catch
    a_catch = i.catch_decel_g * G
    t_catch = v / a_catch
    e_catch_loss = (e_bucket - e_recovered)
    p_catch_peak = e_bucket / t_catch
    p_catch_loss = e_catch_loss / i.cadence_s
    e_payload = 0.5 * i.payload_kg * v * v
    recovered_yr = e_recovered * shots_per_year
    array_yr = e_drive * shots_per_year
    # assembly: a bench pre-assembles the segment, a line team sets it in
    # place. The bench is the bottleneck, so it is the one that scales.
    segs = accel_segments + catch_segments
    joints = (accel_segments - 1) + (catch_segments - 1)
    bolts = joints * i.bolts_per_joint
    crew_hours = segs * (i.bench_hours_per_segment + i.line_hours_per_segment) * i.crew_per_team
    bench_days = segs * i.bench_hours_per_segment / i.workday_h
    line_days = segs * i.line_hours_per_segment / i.workday_h
    team_days = bench_days / i.bench_crews
    team_weeks = team_days / 6.0
    team_days_slow = bench_days * 4.0

    return {
        "inputs": asdict(i),
        "acceleration_m_s2": a,
        "track_m": track,
        "track_km": track / 1000.0,
        "time_s": t_accel,
        "catch_track_m": catch,
        "catch_track_km": catch / 1000.0,
        "moving_mass_kg": moving,
        "energy_kinetic_GJ": e_kin / 1e9,
        "energy_bucket_GJ": e_bucket / 1e9,
        "energy_recovered_GJ": e_recovered / 1e9,
        "energy_drive_GJ": e_drive / 1e9,
        "energy_drive_kWh": e_drive / 3.6e6,
        "energy_drive_MJ_per_kg_payload": e_drive / i.payload_kg / 1e6,
        "energy_payload_GJ": e_payload / 1e9,
        "payload_share_pct": 100.0 * e_payload / e_kin,
        "bucket_share_pct": 100.0 * e_bucket / e_kin,
        "recov_share_of_kinetic_pct": 100.0 * e_recovered / e_kin,
        "catch_accel_m_s2": a_catch,
        "catch_time_s": t_catch,
        "catch_peak_MW": p_catch_peak / 1e6,
        "catch_loss_GJ": e_catch_loss / 1e9,
        "catch_loss_MW": p_catch_loss / 1e6,
        "recovered_TJ_per_year": recovered_yr / 1e12,
        "array_TJ_per_year": array_yr / 1e12,
        "recovered_GWh_per_year": recovered_yr / 3.6e12,
        "bucket_frame_kg": i.bucket_frame_kg,
        "bucket_armature_kg": i.bucket_armature_kg,
        "bucket_shoe_kg": i.bucket_shoe_kg,
        "bucket_cradle_kg": i.bucket_cradle_kg,
        "bucket_release_kg": i.bucket_release_kg,
        "bucket_weight_N": i.bucket_kg * g_moon,
        "power_avg_MW": p_avg / 1e6,
        "power_peak_MW": p_peak / 1e6,
        "power_terminal_MW": p_terminal / 1e6,
        "shots_per_year": shots_per_year,
        "throughput_t_per_year": throughput_t,
        "solar_m2": solar_m2,
        "solar_ha": solar_m2 / 10000.0,
        "kg_per_m": kg_per_m,
        "structure_kg_per_m": struct,
        "coils_accel": math.ceil(track / i.coil_pitch_m),
        "segments_accel": accel_segments,
        "segments_catch": catch_segments,
        "segment_mass_t": seg_mass / 1000.0,
        "track_mass_t": track_t,
        "starship_flights": flights,
        "segments_per_load": i.starship_payload_t * 1000.0 / seg_mass,
        "segments_total": accel_segments + catch_segments,
        "seg_coils": seg_coils,
        "seg_coil_kg": seg_coils * i.coil_mass_kg,
        "seg_spine_kg": i.spine_kg_per_m * i.segment_length_m,
        "seg_rail_kg": i.rail_kg_per_m * i.segment_length_m,
        "seg_bus_kg": i.bus_kg_per_m * i.segment_length_m,
        "v_escape_m_s": v_esc,
        "v_inf_m_s": v_inf,
        "moon_g_m_s2": g_moon,
        "bucket_cycle_s": t_accel + t_catch,
        "catch_track_mass_t": (math.ceil(catch / i.segment_length_m)) * kg_per_m * i.segment_length_m / 1000.0,
        "catch_clear_s": catch / v,
        "turnaround_s": i.cadence_s * i.buckets_in_service,
        "array_GWh_per_year": array_yr / 3.6e12,
        "no_recovery_ratio": (e_kin / i.drive_efficiency) / e_drive,
        "payload_input_share_pct": 100.0 * e_payload / e_drive,
        "drive_loss_share_pct": 100.0 * e_drive * (1.0 - i.drive_efficiency) / e_drive,
        "catch_loss_share_pct": 100.0 * e_catch_loss / e_drive,
        "bucket_set_t": i.buckets_in_service * i.bucket_kg / 1000.0,
        "shoe_sets_per_year": shots_per_year / i.shoe_life_shots,
        "earth_track_ratio": (i.earth_escape_v_ms / v) ** 2,
        "seg_weight_N": seg_mass * g_moon,
        "shots_per_day": 86400.0 / i.cadence_s,
        "night_days": night_days,
        "night_TJ": night_tj,
        "payback_days": payback_days,
        "buffer_GJ": buffer / 1e9,
        "buffer_kWh": buffer / 3.6e6,
        "recharge_s": recharge,
        "joints": joints,
        "bolts": bolts,
        "crew_hours": crew_hours,
        "bench_days": bench_days,
        "line_days": line_days,
        "team_days": team_days,
        "team_weeks": team_weeks,
        "team_days_slow": team_days_slow,
        "bench_days_four": bench_days / 4.0,
    }


def sensitivity(i: Inputs) -> list:
    rows = []
    for g in (10.0, 20.0, 50.0, 100.0):
        j = Inputs(**{**asdict(i), "accel_g": g})
        out = solve(j)
        rows.append((g, out["track_km"], out["time_s"], out["power_terminal_MW"],
                     out["track_mass_t"], out["starship_flights"]))
    return rows


def report(out: dict, rows: list) -> str:
    L = []
    L.append("ST-1  the reference satellite thrower")
    L.append("=" * 46)
    L.append("payload %s kg, bucket %s kg, exit %.0f m/s, %.0f g, cadence %.0f s" % (
        fmt(out["inputs"]["payload_kg"]), fmt(out["inputs"]["bucket_kg"]),
        out["inputs"]["exit_v_ms"], out["inputs"]["accel_g"], out["inputs"]["cadence_s"]))
    L.append("")
    L.append("lunar escape")
    L.append("  escape speed        %10.1f m/s" % out["v_escape_m_s"])
    L.append("  excess over escape  %10.1f m/s" % out["v_inf_m_s"])
    L.append("  surface gravity     %10.3f m/s2" % out["moon_g_m_s2"])
    L.append("  Earth-site track    %10.1fx  (same payload, same g, %s m/s)" % (
        out["earth_track_ratio"], fmt(out["inputs"]["earth_escape_v_ms"])))
    L.append("")
    L.append("kinematics")
    L.append("  acceleration        %10.2f m/s2" % out["acceleration_m_s2"])
    L.append("  accelerator track   %10.3f km  (%d coils)" % (out["track_km"], out["coils_accel"]))
    L.append("  time on track       %10.2f s" % out["time_s"])
    L.append("  catch track (%.0f g) %9.3f km" % (out["inputs"]["catch_decel_g"], out["catch_track_km"]))
    L.append("")
    L.append("energy and power")
    L.append("  kinetic per shot    %10.3f GJ  (%s kg moving)" % (out["energy_kinetic_GJ"], fmt(out["moving_mass_kg"])))
    L.append("  bucket energy       %10.3f GJ" % out["energy_bucket_GJ"])
    L.append("  recovered at catch  %10.3f GJ" % out["energy_recovered_GJ"])
    L.append("  drive input         %10.3f GJ  (%.0f kWh, %.2f MJ per kg of payload)" % (
        out["energy_drive_GJ"], out["energy_drive_kWh"], out["energy_drive_MJ_per_kg_payload"]))
    L.append("  average power       %10.2f MW" % out["power_avg_MW"])
    L.append("  mean power in shot  %10.2f MW" % out["power_peak_MW"])
    L.append("  power at release    %10.2f MW" % out["power_terminal_MW"])
    L.append("  solar array         %10.0f m2  (%.1f ha)" % (out["solar_m2"], out["solar_ha"]))
    L.append("  catch track         %10.2f s at %.0f g, %.1f MW peak, %.1f MW lost" % (
        out["catch_time_s"], out["inputs"]["catch_decel_g"], out["catch_peak_MW"], out["catch_loss_MW"]))
    L.append("  energy split        %10.0f%% bucket, %.0f%% payload, %.0f%% recovered" % (
        out["bucket_share_pct"], out["payload_share_pct"], out["recov_share_of_kinetic_pct"]))
    L.append("  catch track mass    %10.0f t  (%d segments, in KIT 10)" % (
        out["catch_track_mass_t"], out["segments_catch"]))
    L.append("  payload clear       %10.2f s  (time to pass the catch track at %s m/s)" % (
        out["catch_clear_s"], fmt(out["inputs"]["exit_v_ms"])))
    L.append("  bucket cycle        %10.2f s  (%.2f s on track + %.2f s stopping)" % (
        out["bucket_cycle_s"], out["time_s"], out["catch_time_s"]))
    L.append("  shot buffer         %10.3f GJ  (%.0f kWh, refilled in %.1f s)" % (
        out["buffer_GJ"], out["buffer_kWh"], out["recharge_s"]))
    L.append("  one lunar night     %10.1f TJ  (%.1f days at average power)" % (
        out["night_TJ"], out["night_days"]))
    L.append("")
    L.append("throughput and mass")
    L.append("  shots per year      %10.0f  (%.0f per day)" % (out["shots_per_year"], out["shots_per_day"]))
    L.append("  payload per year    %10.0f t" % out["throughput_t_per_year"])
    L.append("  track mass          %10.0f t  (%.0f kg/m, %d + %d segments of %.1f t)" % (
        out["track_mass_t"], out["kg_per_m"], out["segments_accel"], out["segments_catch"],
        out["segment_mass_t"]))
    L.append("  launch-vehicle loads %9.1f  (at %s t each, %.0f segments)" % (
        out["starship_flights"], fmt(out["inputs"]["starship_payload_t"]),
        out["segments_per_load"]))
    L.append("  mass payback        %10.2f days of full-rate running" % out["payback_days"])
    L.append("  shoe sets per year  %10.0f  (at %.0f shots a set)" % (
        out["shoe_sets_per_year"], out["inputs"]["shoe_life_shots"]))
    L.append("  array per year      %10.1f TJ  (%.1f GWh); catch returns %.1f TJ" % (
        out["array_TJ_per_year"], out["array_TJ_per_year"] / 3.6,
        out["recovered_TJ_per_year"]))
    L.append("")
    L.append("one segment (KIT 10)")
    L.append("  coils               %10s x %s kg  = %s kg" % (
        fmt(out["seg_coils"]), fmt(out["inputs"]["coil_mass_kg"]), fmt(out["seg_coil_kg"])))
    L.append("  spine               %10s kg" % fmt(out["seg_spine_kg"]))
    L.append("  rail                %10s kg" % fmt(out["seg_rail_kg"]))
    L.append("  bus bar             %10s kg" % fmt(out["seg_bus_kg"]))
    L.append("  segment total       %10s kg  (%.2f kN under lunar gravity)" % (
        fmt(out["seg_coil_kg"] + out["seg_spine_kg"] + out["seg_rail_kg"] + out["seg_bus_kg"]),
        out["seg_weight_N"] / 1000.0))
    L.append("")
    L.append("assembly (KIT 70)")
    L.append("  segments            %10d  (%d accelerator + %d catch)" % (
        out["segments_total"], out["segments_accel"], out["segments_catch"]))
    L.append("  joints              %10d" % out["joints"])
    L.append("  flange bolts        %10d  (%s per joint)" % (
        out["bolts"], fmt(out["inputs"]["bolts_per_joint"])))
    L.append("  crew hours          %10.0f  (%s crew, %s h bench + %s h line per segment)" % (
        out["crew_hours"], fmt(out["inputs"]["crew_per_team"]),
        fmt(out["inputs"]["bench_hours_per_segment"]), fmt(out["inputs"]["line_hours_per_segment"])))
    L.append("  bench days          %10.0f  (%s bench team, %s h days)" % (
        out["bench_days"], fmt(out["inputs"]["bench_crews"]), fmt(out["inputs"]["workday_h"])))
    L.append("  line days           %10.0f  (not the bottleneck)" % out["line_days"])
    L.append("  four bench teams    %10.0f  days" % out["bench_days_four"])
    L.append("  at 4x the bench time %9.0f  days" % out["team_days_slow"])
    L.append("")
    L.append("acceleration trade")
    L.append("  %6s %10s %8s %10s %12s %10s" % ("g", "track km", "t s", "release MW", "track t", "loads"))
    for g, km, t, pmw, tt, fl in rows:
        L.append("  %6.0f %10.2f %8.2f %10.0f %12.0f %10.1f" % (g, km, t, pmw, tt, fl))
    return "\n".join(L)


def fmt(x):
    x = float(x)
    return ("%d" % x) if abs(x - round(x)) < 1e-9 else ("%.1f" % x)


def main():
    i = Inputs()
    out = solve(i)
    rows = sensitivity(i)
    # the segment parts must add up to the segment mass
    parts = out["seg_coil_kg"] + out["seg_spine_kg"] + out["seg_rail_kg"] + out["seg_bus_kg"]
    assert abs(parts - out["segment_mass_t"] * 1000.0) < 1e-6, "segment parts do not add up"
    # and the five parts of the bucket must add up to the bucket
    bucket_parts = sum(out[k] for k in ("bucket_frame_kg", "bucket_armature_kg", "bucket_shoe_kg",
                                        "bucket_cradle_kg", "bucket_release_kg"))
    assert abs(bucket_parts - out["inputs"]["bucket_kg"]) < 1e-6, "bucket parts do not add up"
    if "--json" in sys.argv:
        print(json.dumps(out, indent=2))
        return
    print(report(out, rows))
    (HERE / "baseline.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
