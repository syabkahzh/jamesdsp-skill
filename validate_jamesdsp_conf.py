#!/usr/bin/env python3
"""Validate a JamesDSP .conf file for completeness, types, and array formats.

Usage: python3 validate_jamesdsp_conf.py <path/to/config.conf>

Exits 0 if valid, 1 if errors found. Prints detailed diagnostics.
"""
import sys, re, os

# ── All 51 mandatory keys, grouped by expected type ─────────────────────
BOOL_KEYS = {
    "bass_enable", "compander_enable", "convolver_enable", "crossfeed_enable",
    "ddc_enable", "graphiceq_enable", "liveprog_enable", "master_enable",
    "reverb_enable", "stereowide_enable", "tone_enable", "tube_enable",
}
INT_KEYS = {
    "bass_maxgain", "compander_granularity", "compander_time_freq_transforms",
    "convolver_optimization_mode", "crossfeed_bs2b_fcut", "crossfeed_bs2b_feed",
    "crossfeed_mode", "master_limrelease", "master_limthreshold", "master_postgain",
    "reverb_lpf_bass", "reverb_lpf_damp", "reverb_lpf_input", "reverb_lpf_output",
    "reverb_osf", "stereowide_level", "tone_filtertype", "tone_interpolation",
    "tube_pregain",
}
FLOAT_KEYS = {
    "compander_timeconstant", "reverb_bassboost", "reverb_decay", "reverb_delay",
    "reverb_finaldry", "reverb_finalwet", "reverb_lfo_spin", "reverb_lfo_wander",
    "reverb_reflection_amount", "reverb_reflection_factor", "reverb_reflection_width",
    "reverb_wet", "reverb_width",
}
ARRAY_KEYS = {
    "compander_response": 14,   # 7 freqs + 7 gains
    "tone_eq": 30,              # 15 freqs + 15 gains
    "convolver_waveform_edit": 6,
}
STRING_KEYS = {
    "convolver_file", "ddc_file", "graphiceq_param", "liveprog_file",
}
ALL_KEYS = BOOL_KEYS | INT_KEYS | FLOAT_KEYS | ARRAY_KEYS.keys() | STRING_KEYS
EXPECTED_COUNT = len(ALL_KEYS)  # 51

FLOAT_RE = re.compile(r'^-?\d+\.\d+$')
INT_RE   = re.compile(r'^-?\d+$')
ARRAY_ELEM_RE = re.compile(r'^-?\d+(?:\.\d+)?$')


def parse_conf(path):
    """Parse key=value lines, return dict or raise."""
    d = {}
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            if line.startswith('#'):
                continue
            if '=' not in line:
                raise ValueError(f"Line {lineno}: no '=' found in '{line}'")
            key, val = line.split('=', 1)
            if ' ' in key.strip() or ' ' in val.strip() and key.strip() not in ('graphiceq_param',):
                # graphiceq_param legitimately contains spaces; check others
                pass  # handled below
            d[key.strip()] = val.strip()
    return d


def validate(path):
    errors = []
    warnings = []

    if not os.path.isfile(path):
        return [f"File not found: {path}"], []

    try:
        d = parse_conf(path)
    except ValueError as e:
        return [str(e)], []

    # 1. Key completeness
    present = set(d.keys())
    missing = ALL_KEYS - present
    extra = present - ALL_KEYS
    if len(present) != EXPECTED_COUNT:
        errors.append(f"Key count: {len(present)}, expected {EXPECTED_COUNT}")
    if missing:
        errors.append(f"Missing keys ({len(missing)}): {', '.join(sorted(missing))}")
    if extra:
        warnings.append(f"Unknown keys ({len(extra)}): {', '.join(sorted(extra))}")

    # 2. Type validation
    for k in BOOL_KEYS:
        if k in d and d[k] not in ('true', 'false'):
            errors.append(f"{k}: expected 'true' or 'false', got '{d[k]}'")

    for k in INT_KEYS:
        if k in d and not INT_RE.match(d[k]):
            errors.append(f"{k}: expected integer, got '{d[k]}'")

    for k in FLOAT_KEYS:
        if k in d:
            v = d[k]
            # Allow both fixed-decimal and integer-looking floats
            if not re.match(r'^-?\d+\.\d+$', v) and not re.match(r'^-?\d+$', v):
                errors.append(f"{k}: expected float (e.g. '0.00000'), got '{v}'")

    # 3. Array validation
    for k, expected_len in ARRAY_KEYS.items():
        if k not in d:
            continue
        raw = d[k]
        if ' ' in raw:
            errors.append(f"{k}: contains spaces (not allowed in arrays): '{raw[:60]}...'")
        if raw.endswith(';'):
            errors.append(f"{k}: trailing semicolon detected")
        parts = raw.split(';')
        if len(parts) != expected_len:
            errors.append(f"{k}: expected {expected_len} elements, got {len(parts)}")
        else:
            for i, p in enumerate(parts):
                if not ARRAY_ELEM_RE.match(p):
                    errors.append(f"{k}[{i}]: invalid numeric value '{p}'")

    # 4. graphiceq_param format check
    if 'graphiceq_param' in d:
        gp = d['graphiceq_param']
        if not gp.startswith('GraphicEQ: '):
            errors.append(f"graphiceq_param: must start with 'GraphicEQ: ', got '{gp[:40]}...'")
        else:
            if gp.endswith(';'):
                warnings.append("graphiceq_param: trailing semicolon (may cause parse issues)")
            if ';' in gp:
                pairs = [p.strip() for p in gp[len('GraphicEQ: '):].split(';') if p.strip()]
                for i, pair in enumerate(pairs):
                    parts = pair.split()
                    if len(parts) < 2:
                        errors.append(f"graphiceq_param pair {i}: expected 'freq gain', got '{pair}'")

    # 5. No spaces around =
    with open(path) as f:
        for lineno, line in enumerate(f, 1):
            stripped = line.strip()
            if not stripped or stripped.startswith('#') or '=' not in stripped:
                continue
            key, val = stripped.split('=', 1)
            if key != key.rstrip() or val != val.lstrip():
                errors.append(f"Line {lineno}: spaces around '=' in '{stripped[:50]}'")

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <config.conf>", file=sys.stderr)
        sys.exit(1)

    path = sys.argv[1]
    errors, warnings = validate(path)

    if errors:
        print(f"❌ {len(errors)} error(s) found:\n")
        for e in errors:
            print(f"  ERROR: {e}")
    else:
        print("✅ Config is valid — all 51 keys present, types correct, arrays well-formed.")

    if warnings:
        print(f"\n⚠️  {len(warnings)} warning(s):")
        for w in warnings:
            print(f"  WARN: {w}")

    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()