# Deterministic Medical Tools

## BMI

### Formula

BMI is calculated as:

BMI = weight_kg / height_m^2

where:

- `weight_kg`: body weight in kilograms.
- `height_m`: body height in meters.

The public tool input uses `height_cm` and converts it deterministically to meters.

### Inputs

| Input | Unit | Constraint |
|---|---|---|
| `weight_kg` | kg | finite, > 0 |
| `height_cm` | cm | finite, > 0 |

### Output

The tool returns a `MedicalToolResult` containing:

- `tool_name`
- `value`
- `unit`
- `formula`
- `inputs`

### Assumptions

- Weight is supplied in kilograms.
- Height is supplied in centimeters.
- Height conversion is `height_m = height_cm / 100`.
- No clinical interpretation is performed.
- No BMI category is assigned by this tool.
- No recommendation is generated.
- No rounding is performed by the calculation layer.

### Error behavior

Invalid type or schema:

`pydantic.ValidationError`

Invalid numeric/domain value:

`UnsupportedInputError`

Unexpected arithmetic failure:

`CalculationError`