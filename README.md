# Edge Quality Inspection

Automated quality inspection needs to distinguish total defect area from the geometry of individual defects. This demo uses small synthetic grayscale arrays so every flagged pixel can be understood.

[![Tests](https://github.com/Ykpern/edge-quality-inspection/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/edge-quality-inspection/actions/workflows/tests.yml)

## A single dark pixel in a two-by-two part

P1 is uniform; P2 contains one marked dark pixel out of four, yielding a defect ratio of 0.25. With a maximum ratio of 0.1, one of two parts is rejected.

| Measurement | Result | Report field |
| --- | --- | --- |
| Fraction passing the core rule | `0.5` | `pass_rate` |
| Independently rejected parts | `1` | `engineering_analysis.rejected` |
| Bounding boxes and defect ratios | 2 items; first: `{"id": "P1", "defects": [], "ratio": 0.0, "rejected": false}` | `engineering_analysis.parts` |

`parts` contains IDs and rectangular pixel grids; `max_defect_ratio` is the sample rejection limit.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `parts`: array (2 items; object); `max_defect_ratio`: number.

## An area ratio loses spatial detail

The inspector marks dark pixels and compares their ratio against a configurable maximum. The independent geometry analysis performs four-neighbour flood fill over the defect mask, obtains bounding boxes and reports component sizes and rejection states.

Flood filling adjacent defect pixels gives component area and bounding boxes. Two parts can have identical defect ratios but different component shapes, which is why geometry is reported separately.

### Defect geometry and rejection criteria

The independent inspector flood-fills adjacent below-threshold pixels and derives the aggregate defect ratio from the identified components.

```mermaid
flowchart TD
    A["Grayscale part image"] --> B["Select below-threshold pixels"]
    B --> C{"Unvisited defect pixels?"}
    C -->|Yes| D["Seed connected-component queue"]
    D --> E["Expand four-neighbour connected pixels"]
    E --> F["Calculate area and bounding box"]
    F --> C
    C -->|No| G["Sum component pixel counts"]
    G --> H["Divide by image pixel count"]
    H --> I{"Ratio above maximum defect ratio?"}
    I -->|Yes| J["Mark rejected part"]
    I -->|No| K["Mark accepted part"]
    J --> L["Geometry and batch inspection results"]
    K --> L
```

## Interpretation limits

Fixed thresholds and synthetic arrays are not an industrial machine-vision system; lighting, calibration, camera capture and validation are not implemented.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/edge-quality-inspection.git
cd edge-quality-inspection
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`quality_inspector.py`](quality_inspector.py) | Measure contrast and defect ratio | `inspect` |
| [`inspection_batch.py`](inspection_batch.py) | Inspection and geometry report (scenario orchestration) | `base_run`, `run` |
| [`defect_geometry.py`](defect_geometry.py) | Group connected defect pixels | `regions`, `analyze` |

## Follow-up experiment

Add a second adjacent dark pixel, then a disconnected dark pixel; compare component bounding boxes.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_defect_geometry.py`](test_defect_geometry.py) checks the sample invariants, including:

```python
self.assertEqual(report['rejected'], 1)
self.assertEqual(report['parts'][1]['defects'][0]['box'], [0, 0, 0, 0])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_quality_inspector.py
python test_inspection_batch.py
python test_server.py
python test_defect_geometry.py
python test_client.py
python test_batch_runner.py
```
