# Edge Quality Inspection

[![Tests](https://github.com/Ykpern/edge-quality-inspection/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/edge-quality-inspection/actions/workflows/tests.yml)

Automated quality inspection needs to distinguish total defect area from the geometry of individual defects. This demo uses small synthetic grayscale arrays so every flagged pixel can be understood.

## How it works

The inspector marks dark pixels and compares their ratio against a configurable maximum. The independent geometry analysis performs four-neighbour flood fill over the defect mask, obtains bounding boxes and reports component sizes and rejection states.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/edge-quality-inspection.git
cd edge-quality-inspection
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`parts` contains IDs and rectangular pixel grids; `max_defect_ratio` is the sample rejection limit.

| Field | Shape in the fixture |
| --- | --- |
| `parts` | array (2 items; object) |
| `max_defect_ratio` | number |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "parts": [
    {
      "id": "P1",
      "pixels": [
        [
          100,
          100
        ],
        [
          100,
          100
        ]
      ]
    },
    {
      "id": "P2",
      "pixels": [
        [
          10,
          100
        ],
        [
          100,
          100
        ]
      ]
    }
  ],
  "max_defect_ratio": 0.1
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `pass_rate` | Fraction passing the core rule | `0.5` |
| `engineering_analysis.rejected` | Independently rejected parts | `1` |
| `engineering_analysis.parts` | Bounding boxes and defect ratios | 2 items; first: `{"id": "P1", "defects": [], "ratio": 0.0, "rejected": false}` |

The `engineering_analysis` section comes from `defect_geometry.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a second adjacent dark pixel, then a disconnected dark pixel; compare component bounding boxes.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`quality_inspector.py`](quality_inspector.py) | Measure contrast and defect ratio. |
| [`inspection_batch.py`](inspection_batch.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`defect_geometry.py`](defect_geometry.py) | Group connected defect pixels. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `defect_geometry.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_defect_geometry.py`](test_defect_geometry.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['rejected'], 1)
self.assertEqual(report['parts'][1]['defects'][0]['box'], [0, 0, 0, 0])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_quality_inspector.py
python test_inspection_batch.py
python test_server.py
python test_defect_geometry.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Fixed thresholds and synthetic arrays are not an industrial machine-vision system; lighting, calibration, camera capture and validation are not implemented.
