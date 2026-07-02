# generating-jamesdsp-configs

A reference skill for creating, modifying, and validating JamesDSP `.conf` audio profile files. Covers all 51 mandatory keys: spatial reverb, graphic/parametric EQ, bass boost, dynamic compression, crossfeed, stereo widening, convolution, and LiveProg DSP scripting.

## Why

JamesDSP loads flat key-value `.conf` files. Every file must contain exactly 51 keys with the correct types and array formats. A single missing key, trailing semicolon, or wrong type causes the engine to silently reject the entire file. This skill eliminates guesswork.

## What's inside

- `SKILL.md` -- full parameter reference for all 51 keys, array format specs, acoustic modeling guidance (small room, semi-hall, large hall, through-barrier ambience), worked examples, and a complete baseline template.
- `validate_jamesdsp_conf.py` -- standalone Python script that checks key completeness, type correctness, array length, spacing rules, and `graphiceq_param` format.

## Usage

```bash
python3 validate_jamesdsp_conf.py path/to/config.conf
```

Returns a zero exit code only when the file fully passes all checks.

## Key features

- maps acoustic descriptions ("small room", "semi-hall", "adjacent room bleed") into reverb parameter values
- provides baseline template with all effects disabled -- copy and modify only what you need
- validates arrays, booleans, integers, floats, and the `GraphicEQ:` string format
- documents parameter relationships (e.g., crossfeed mode overrides, convolver file requirements)

## Compatibility

Works with any JamesDSP engine that reads the standard `.conf` format.
