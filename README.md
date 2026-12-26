# SWYNEX Task 1: Map Sensor Flow

A beginner IoT project that simulates energy monitoring. **It uses the supplied synthetic data and does not connect to physical hardware or any real cloud service.**

![Architecture](diagram/architecture.png)

## Objective
Show how a sensor reading travels to storage and display, and how bad readings are caught on the way.

## Flow
**Implemented (runs on your computer)**
1. `input/practice-data.csv` supplies the readings.
2. `pipeline.py` validates each row.
3. Invalid rows go to `output/rejected.csv` with the reason.
4. Valid rows are stored in the SQLite database `output/energy.db`.
5. `output/dashboard.html` is built from the database: readings, average watts, peak watts and average voltage per sensor.

**Proposed for the future (design only, not built or tested)**
An energy sensor would feed an ESP32, which would add a timestamp and sensor ID and send the reading over Wi-Fi to an MQTT broker. The Python program would subscribe to it instead of reading the CSV.

## Technologies
| Technology | Why |
|---|---|
| Python 3 standard library | Beginner friendly, nothing to install |
| CSV | Matches the supplied data and is easy to inspect |
| SQLite | A database in one file, no server needed |
| HTML and CSS | Dashboard opens in any browser |
| Graphviz (optional) | Draws the diagram from `architecture.dot`; not needed to run the project |

ESP32, Wi-Fi and MQTT (proposed): a low-cost board with built-in Wi-Fi and a lightweight messaging protocol.

## Input files
| File | Purpose |
|---|---|
| `input/practice-data.csv` | 160 synthetic readings, used by the pipeline |
| `input/data-dictionary.csv` | Supplied field descriptions (reference) |
| `input/mock-input.json` | Supplied sample input (reference, not used by the code) |
| `tests/*.csv` | Synthetic test readings created for this task |

## Output files
| File | Purpose |
|---|---|
| `output/energy.db` | Accepted readings |
| `output/dashboard.html` | Summary per sensor |
| `output/rejected.csv` | Line number, the five original fields, rejection reason |
| `validation-results.csv` | Test results |
| `output/test_log.txt`, `output/evidence/` | Test evidence |

## How to run
1. Install Python 3.
2. Unzip the project and open a terminal inside `SWYNEX-Map-sensor-flow`.
3. Run `python pipeline.py` (use `python3` on macOS or Linux).
   Expected: `Read 160, stored 160, rejected 0`
4. Open `output/dashboard.html` in a browser.
5. Run `python run_tests.py`. Expected: three `PASS` lines.

Both commands overwrite earlier outputs. To try another file: `python pipeline.py tests/T03_violation.csv`, then run `python pipeline.py` again to restore the main outputs.

## Validation rules
| Field | Rule |
|---|---|
| All five | Must not be missing or empty |
| timestamp | `YYYY-MM-DDTHH:MM:SSZ` (UTC) |
| sensor_id | `SENSOR-` followed by exactly three digits, e.g. `SENSOR-001` |
| watts | Number from 0 to 500, inclusive |
| voltage | Number from 0 to 12, inclusive |
| status | `open`, `pending` or `closed` (lower case) |
| timestamp + sensor_id | No duplicates |

Rejected values are never corrected or filled in.

## Assumptions
- The watt and voltage limits and the sensor ID format are project assumptions based on the practice data. They are not real electrical standards or SWYNEX requirements.
- The data dictionary does not say what `status` means, so it is stored as supplied.
- Averages use only accepted readings.

## Limitations
- No sensor, ESP32, Wi-Fi, MQTT broker or cloud service was used.
- The dashboard is not live; run the pipeline again to refresh it.
- The values are fictional: 3-12 V is not realistic for mains energy monitoring.
- Only three test cases are run, so not every validation rule is tested.
- No login or encryption.
