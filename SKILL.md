---
name: generating-jamesdsp-configs
description: Use when generating, modifying, or validating JamesDSP .conf audio profile files for spatial reverb, EQ, bass boost, dynamic compression, crossfeed, stereo widening, convolution, or LiveProg DSP scripting
---

# Generating JamesDSP Configs

## Overview

JamesDSP uses flat key-value `.conf` files to initialize its DSP engine. Every config **must contain all 51 keys** — omitting any single key causes the engine to reject the entire file on load. This skill provides the complete parameter specification, array format rules, parameter relationships, and a validation script for generating import-ready configs.

**Core principle:** A valid JamesDSP config is a complete 51-key file with correct types, properly formatted arrays, and no trailing semicolons. Generate nothing without this reference — wrong types or missing keys cause silent engine rejection.

## When to Use

- Creating a new JamesDSP `.conf` profile from an acoustic or EQ description
- Modifying an existing profile's reverb, EQ, compander, crossfeed, or stereo widening parameters
- Validating a generated or imported `.conf` file for syntax and completeness
- Converting acoustic-space descriptions ("small room", "semi-hall", "adjacent room bleed") into JamesDSP reverb parameter values

## Complete Parameter Reference

All 51 keys, grouped by subsystem. **Every key is mandatory.**

### Master / Limiter

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `master_enable` | bool | `true`\|`false` | Enable master limiter + postgain stage |
| `master_limrelease` | int | ≥0 | Limiter release time in ms (typical: 60) |
| `master_limthreshold` | int | -100..0 | Limiter threshold in dBFS; 0 = no limiting; negative activates |
| `master_postgain` | int | -100..20 | Post-limiter output gain in dB; 0 = unity |

### Bass Boost

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `bass_enable` | bool | `true`\|`false` | Enable dynamic bass boost |
| `bass_maxgain` | int | 0..6 | Maximum bass boost gain in dB |

### Compander (Dynamic Range Compressor)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `compander_enable` | bool | `true`\|`false` | Enable frequency-domain compressor |
| `compander_granularity` | int | 0..2 | Band count: 0=15 bands, 1=30 bands, 2=custom crossover |
| `compander_response` | array | **14 values** (see Array Specs) | 7 crossover frequencies (Hz) + 7 linear-scale gain targets |
| `compander_time_freq_transforms` | int | 0..1 | Transform mode (0=default) |
| `compander_timeconstant` | float | >0 | Attack/release time constant in seconds (typical: 0.16) |

### Convolver

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `convolver_enable` | bool | `true`\|`false` | Enable convolution (impulse response processing) |
| `convolver_file` | string | Absolute path or empty | Path to impulse response WAV file |
| `convolver_optimization_mode` | int | 0..1 | 0=quality, 1=performance |
| `convolver_waveform_edit` | array | **6 values** (see Array Specs) | Waveform editing parameters (integers) |

### Crossfeed (BS2B Headphone)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `crossfeed_enable` | bool | `true`\|`false` | Enable BS2B crossfeed for headphone binaural correction |
| `crossfeed_mode` | int | 0..2 | 0=custom, 1=BS2B Default, 2=BS2B Deep |
| `crossfeed_bs2b_fcut` | int | 200..2000 | Crossover frequency in Hz (used when mode=0; mode 1 & 2 have fixed values) |
| `crossfeed_bs2b_feed` | int | 10..200 | Feed level in dB×10 (used when mode=0; mode 1 & 2 have fixed values) |

### DDC (ViPER-DDC)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `ddc_enable` | bool | `true`\|`false` | Enable ViPER-DDC headphone correction |
| `ddc_file` | string | Absolute path or empty | Path to .ddc configuration file |

### Graphic EQ

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `graphiceq_enable` | bool | `true`\|`false` | Enable arbitrary response equalizer |
| `graphiceq_param` | string | `GraphicEQ:` prefix format | Frequency–gain pairs (see Format Spec below) |

### LiveProg

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `liveprog_enable` | bool | `true`\|`false` | Enable live programmable DSP (EEL2 scripts) |
| `liveprog_file` | string | Absolute path or empty | Path to `.eel` script file |

### Reverb (Virtual Room)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `reverb_enable` | bool | `true`\|`false` | Enable reverb engine |
| `reverb_decay` | float | 0..20 | Decay time in **seconds**; higher = longer reverb tail |
| `reverb_delay` | float | Typically negative | Pre-delay in internal units; **more negative = longer gap** before first reflections |
| `reverb_finaldry` | float | -100..0 | Dry (direct) signal level in **dB**; 0=unity, -100=silent. Lower = less direct audio |
| `reverb_finalwet` | float | -100..0 | Wet (reverb) output level in **dB** |
| `reverb_wet` | float | -100..20 | Wet signal input gain in dB; positive boosts reverb, negative attenuates |
| `reverb_bassboost` | float | 0..1 | Bass boost amount in reverb tail (0=none, 1=max) |
| `reverb_width` | float | 0..1 | Stereo width multiplier for reverb (0=mono, 1=full stereo) |
| `reverb_reflection_amount` | float | 0..1 | Early reflections amount (0=none, 1=max) |
| `reverb_reflection_factor` | float | 0..1 | Early reflections strength/decay factor |
| `reverb_reflection_width` | float | 0..1 | Stereo width of early reflections |
| `reverb_lfo_spin` | float | 0..10 | LFO modulation depth for reverb tail spatial rotation |
| `reverb_lfo_wander` | float | 0..10 | LFO modulation depth for reverb tail spectral wandering |
| `reverb_lpf_bass` | int | 0..20000 | Low-pass cutoff for bass in reverb tail (Hz). Lower = duller |
| `reverb_lpf_damp` | int | 0..20000 | High-frequency damping cutoff (Hz). Lower = darker reverb tail |
| `reverb_lpf_input` | int | 0..20000 | Input low-pass filter cutoff (Hz) |
| `reverb_lpf_output` | int | 0..20000 | Output low-pass filter cutoff (Hz) |
| `reverb_osf` | int | 1..8 | Oversampling factor; higher = better quality, more CPU |

### Stereo Wide

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `stereowide_enable` | bool | `true`\|`false` | Enable stereo widening |
| `stereowide_level` | int | 0..100 | Stereo widening amount (0=mono, 100=max width) |

### Tone (Parametric EQ)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `tone_enable` | bool | `true`\|`false` | Enable parametric EQ |
| `tone_eq` | array | **30 values** (see Array Specs) | 15 center frequencies (Hz) + 15 gains (dB) |
| `tone_filtertype` | int | 0..5 | Filter type: 0=minimum phase FIR, others vary by version |
| `tone_interpolation` | int | 0..1 | Interpolation method: 0=default |

### Tube (Analog Modeling)

| Key | Type | Constraint | Semantics |
|---|---|---|---|
| `tube_enable` | bool | `true`\|`false` | Enable tube amplifier simulation |
| `tube_pregain` | int | 0..1000 | Pregain in internal units; drives tube saturation intensity |

## Array Format Specifications

### `compander_response` — exactly 14 values

```
freq0;freq1;freq2;freq3;freq4;freq5;freq6;gain0;gain1;gain2;gain3;gain4;gain5;gain6
```

- **Elements 1–7:** Crossover frequencies in Hz (float, ascending: e.g. 95.0 → 7500.0)
- **Elements 8–14:** Linear-scale gain targets (float, can be negative/zero/positive)
- Separator: `;` only, no spaces. No trailing `;`.

Example: `95.0;200.0;400.0;800.0;1600.0;3400.0;7500.0;0.225905;0;0;-0.0360776;-0.0590949;0.18194;0.102608`

### `tone_eq` — exactly 30 values

```
freq0;freq1;...;freq14;gain0;gain1;...;gain14
```

- **Elements 1–15:** Center frequencies in Hz (float, ascending: 25.0 → 16000.0, ISO 1/3-octave)
- **Elements 16–30:** Gains in dB (float, can be negative/zero/positive)
- Separator: `;` only, no spaces. No trailing `;`.

Flat EQ (all zero gain): `25.0;40.0;63.0;100.0;160.0;250.0;400.0;630.0;1000.0;1600.0;2500.0;4000.0;6300.0;10000.0;16000.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0`

### `convolver_waveform_edit` — exactly 6 values

```
v0;v1;v2;v3;v4;v5
```

All integers. Default/flat: `-80;-100;0;0;0;0`

### `graphiceq_param` — string format (not semicolon-delimited array)

```
GraphicEQ: freq gain; freq gain; ...; freq gain
```

- Prefix must be exactly `GraphicEQ: ` (including the space after colon)
- Each pair: `frequency gain` separated by a **space** within the pair
- Pairs separated by `;` and optional space
- No trailing `;`

Flat example: `GraphicEQ: 25 0; 40 0; 63 0; 100 0; 160 0; 250 0; 400 0; 630 0; 1000 0; 1600 0; 2500 0; 4000 0; 6300 0; 10000 0; 16000 0`

Modified example (with cuts): `GraphicEQ: 25 0; 40 0; 63 0; 100 0; 160 0; 250 0; 400 -12.7; 630 0; 1000 -29.3; 1600 -20.6; 2500 -38.1; 4000 -38; 6300 -39.9; 10000 -49; 16000 -40.4`

## Parameter Relationships

| If this is set... | Then these must be correct |
|---|---|
| `crossfeed_mode=1` | `bs2b_fcut` and `_feed` still required in file but overridden by BS2B Default preset (700 Hz, 4.5 dB) |
| `crossfeed_mode=2` | Same — overridden by BS2B Deep preset (650 Hz, 9.0 dB) |
| `crossfeed_mode=0` | `bs2b_fcut` and `_feed` are user-controlled |
| `convolver_enable=false` | `convolver_file` can be empty string; `convolver_waveform_edit` still required |
| `convolver_enable=true` | `convolver_file` must be a valid absolute path to a WAV file |
| `ddc_enable=false` | `ddc_file` can be empty string |
| `ddc_enable=true` | `ddc_file` must be a valid absolute path |
| `liveprog_enable=false` | `liveprog_file` can be empty string |
| `liveprog_enable=true` | `liveprog_file` must be a valid absolute path to `.eel` file |
| `reverb_enable=false` | All `reverb_*` float/int values can be 0 but **must still be present** |
| `reverb_enable=true` | All `reverb_*` values are active and must be acoustically meaningful |
| `tone_enable=false` | `tone_eq`, `tone_filtertype`, `tone_interpolation` still required (can be flat/0) |
| `graphiceq_enable=false` | `graphiceq_param` still required — must contain valid `GraphicEQ:` format |

## Validation Recipe

1. **Key completeness:** Count keys. Must be exactly 51. Missing any → file rejected on load.
2. **Type correctness:**
   - Booleans: lowercase `true` or `false`
   - Integers: no decimal point (e.g., `4` not `4.0`)
   - Floats: include decimal notation (e.g., `0.00000`, `-39.00000`)
   - Arrays: semicolon-separated, no internal spaces, no trailing `;`
3. **Array lengths:**
   - `compander_response`: exactly 14 values
   - `tone_eq`: exactly 30 values
   - `convolver_waveform_edit`: exactly 6 values
4. **String format:** `graphiceq_param` must start with `GraphicEQ: ` prefix
5. **No spaces around `=`**: every line is `key=value`, not `key = value`

Run `validate_jamesdsp_conf.py` (in this skill's directory) to automate all checks. Usage: `python3 validate_jamesdsp_conf.py <path/to/config.conf>`

## Acoustic Modeling Guidance

### Reverb Space Tuning

| Target Space | `reverb_decay` | `reverb_delay` | `reverb_finaldry` | `reverb_wet` | `reverb_lpf_damp` | `reverb_lpf_bass` | `reverb_reflection_*` |
|---|---|---|---|---|---|---|---|
| Small room | 1–2 s | -50 to -100 | -3 to -6 dB | 0 to +1 | 10000+ Hz | 500+ Hz | 0.2–0.3 |
| Semi-hall | 4–6 s | -200 to -250 | -8 to -9 dB | +1 to +2 | 7000–8000 Hz | 200–250 Hz | 0.3 |
| Large hall | 6–8 s | -300 to -400 | -12 to -15 dB | 0 to +1 | 4000–6000 Hz | ~200 Hz | 0.4–0.5 |
| Ambient/through-barrier | 6–7 s | -400 to -500 | -70 dB (silent) | -5 to -6 | 10000–12000 Hz | 400–500 Hz | 0.25–0.3 |

### Spatial Positioning Logic

- **"Inside the space" (insert effect):** Keep `reverb_finaldry` moderate (-3 to -10 dB), `reverb_wet` positive (0 to +2). Listener feels present in the room. Higher `reverb_reflection_factor` (0.9+) for reflective walls.
- **"Outside the space / through barriers" (ambient):** Drop `reverb_finaldry` to -70 dB (silence direct signal), make `reverb_delay` very negative (-400+), reduce `reverb_reflection_factor` (0.6 vs 0.97) — sound arrives muffled through walls. Raise `reverb_lpf_damp` for brighter but distant tail.
- **"Large open space":** Increase `reverb_decay`, increase `reverb_delay` negativity, decrease `reverb_lpf_damp` for darker, more absorbed tail.
- **"Intimate/controlled acoustic":** Lower `reverb_decay` (2–3 s), keep `reverb_finaldry` near -3 to -6 dB, raise `reverb_lpf_damp` for clarity.

### EQ Strategy (tone_eq)

The 15-band parametric EQ uses ISO 1/3-octave frequencies (25 Hz – 16 kHz). Gains are in dB:
- **Music correction:** ±0.5 to ±3 dB on problematic bands
- **Speaker correction:** ±2 to ±5 dB for resonances/nulls
- **Creative coloration:** -5 to +10 dB for V-shape, vocal emphasis, etc.
- Positive values boost that frequency band; negative values cut

### Worked Example: "Semi Hall" vs "Waiting Line"

Two real configs demonstrate the acoustic modeling range:

| Parameter | Semi Hall | Waiting Line | Interpretation |
|---|---|---|---|
| `reverb_finaldry` | -8.8 dB | -70.0 dB | Semi hall: dry signal audible. Waiting line: dry signal silenced (through-wall) |
| `reverb_delay` | -241.9 | -444.7 | Waiting line: nearly 2× the pre-delay — sound travels through barrier |
| `reverb_decay` | 5.75 s | 6.30 s | Waiting line: slightly longer tail (sound persists in adjacent space) |
| `reverb_wet` | +1.2 dB | -5.5 dB | Semi hall: reverb boosted. Waiting line: reverb attenuated (muffled) |
| `reverb_reflection_factor` | 0.97 | 0.61 | Semi hall: highly reflective walls. Waiting line: sound absorbed by barriers |
| `reverb_reflection_width` | 0.74 | 0.56 | Semi hall: wider reflections (open space). Waiting line: narrower (constrained) |
| `reverb_lpf_bass` | 225 Hz | 500 Hz | Semi hall: deeper bass in tail. Waiting line: bass filtered out through walls |
| `reverb_lpf_damp` | 7829 Hz | 11878 Hz | Waiting line: brighter damping — high freqs survive through thin barriers |
| `reverb_bassboost` | 0.13 | 0.22 | Waiting line: slightly more bass boost to compensate for barrier filtering |

Everything else is identical: same EQ, same crossfeed, same compander, same liveprog, same tube, same stereo widening. The entire acoustic transformation is driven by 11 reverb parameters.

## Common Mistakes

| Mistake | Impact | Fix |
|---|---|---|
| Trailing `;` in arrays | Parser rejects file | Arrays end on the last value digit, no `;` |
| Omitted key | Engine rejects entire file | Always include all 51 keys |
| Float sent as integer (`reverb_decay=5` instead of `5.00000`) | Inconsistent formatting; may cause parse errors | Always include decimal places for floats |
| Integer sent as float (`reverb_osf=2.0`) | Engine initialization failure | Use plain integer without decimal |
| Spaces around `=` | Parse failure | No spaces: `key=value` |
| Empty `graphiceq_param` | Parse error | Must contain `GraphicEQ: ` prefix even when disabled |
| `tone_eq` with wrong element count | Parse error | Must be exactly 30 values (15 freq + 15 gain) |
| `compander_response` with wrong count | Parse error | Must be exactly 14 values (7 freq + 7 gain) |
| Spaces inside arrays | Parse error | No spaces within array values |
| Missing `master_enable` | No audio output | Always include and set to `true` |
| Using positive `reverb_finaldry`/`_wet` values | Clipping/distortion | These are dB attenuation: use 0 (unity) or negative |
| Forgetting `reverb_osf` | Missing oversampling setting | Always include; typical value is 2 |

## Quick Reference Template

Complete baseline config with all effects disabled. Copy this and modify only the parameters for your target acoustic space.

```text
bass_enable=true
bass_maxgain=4
compander_enable=true
compander_granularity=2
compander_response=95.0;200.0;400.0;800.0;1600.0;3400.0;7500.0;0.225905;0;0;-0.0360776;-0.0590949;0.18194;0.102608
compander_time_freq_transforms=0
compander_timeconstant=0.16000
convolver_enable=false
convolver_file=
convolver_optimization_mode=0
convolver_waveform_edit=-80;-100;0;0;0;0
crossfeed_bs2b_fcut=650
crossfeed_bs2b_feed=95
crossfeed_enable=false
crossfeed_mode=1
ddc_enable=false
ddc_file=
graphiceq_enable=false
graphiceq_param=GraphicEQ: 25 0; 40 0; 63 0; 100 0; 160 0; 250 0; 400 0; 630 0; 1000 0; 1600 0; 2500 0; 4000 0; 6300 0; 10000 0; 16000 0
liveprog_enable=false
liveprog_file=
master_enable=true
master_limrelease=60
master_limthreshold=0
master_postgain=0
reverb_bassboost=0.00000
reverb_decay=0.00000
reverb_delay=0.00000
reverb_enable=false
reverb_finaldry=0.00000
reverb_finalwet=0.00000
reverb_lfo_spin=0.00000
reverb_lfo_wander=0.00000
reverb_lpf_bass=0
reverb_lpf_damp=0
reverb_lpf_input=0
reverb_lpf_output=0
reverb_osf=2
reverb_reflection_amount=0.00000
reverb_reflection_factor=0.00000
reverb_reflection_width=0.00000
reverb_wet=0.00000
reverb_width=0.00000
stereowide_enable=false
stereowide_level=0
tone_enable=false
tone_eq=25.0;40.0;63.0;100.0;160.0;250.0;400.0;630.0;1000.0;1600.0;2500.0;4000.0;6300.0;10000.0;16000.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0;0.0
tone_filtertype=0
tone_interpolation=0
tube_enable=false
tube_pregain=200
```