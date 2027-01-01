# ECU smoke test assets

Tests, project data and bench files for `ecu-smoke-platform`.

| Folder | Kept by | Content |
|---|---|---|
| `platform/` | Base team | The 64 tests that all projects share: BASE, COM, FM (Failure Management), DIAG, RES and IO (pins and peripherals) |
| `customers/oem-a/` | Customer team | Example of a layer: what all projects for one customer have in common |
| `projects/demo/` | Project team | Complete example that runs on the simulated ECU |
| `projects/demo-oem-a/` | Project team | The same ECU for a customer. Most of its data comes from `customers/oem-a` |
| `projects/demo/pipelines/` | Project team | Example of a pipeline, to paste into the web page |
| `benches/` | Bench | `simulation.yaml` needs no hardware, `example.yaml` shows a real bench |
| `docs/test-specification.md` | | All platform tests in words. Generated from the test files |
| `tools/check_defects.py` | | Breaks the simulated ECU in 38 ways and checks that the tests find it |

`platform/interface.yaml` lists every value and list that the platform tests need, with type and default.
How the layers work together is in `docs/layers.md` of ecu-smoke-platform.

## New project

1. `ecu-smoke new project projects/my-ecu -t platform --layer customers/oem-a` writes a file with everything
   the tests ask for. Without `--layer` it uses only the platform tests.
2. Take the `#` away where your ECU has it. Which variables, messages and limits to use is the decision of the
   engineer. Data that is missing makes a test "not set up", so you can start small.
3. `ecu-smoke validate -t platform -p projects/my-ecu/project.yaml -b benches/<bench>.yaml` names what is
   missing.
4. Put own tests into `projects/my-ecu/tests`, with an own prefix in the ID.

`ecu-smoke explain -t platform -p projects/my-ecu/project.yaml` shows where each value comes from.

Platform tests stay the same for all projects, so do not copy one to change it:

| What you need | How |
|---|---|
| Another limit, time, level or owner in one test | `adjust`, with the reason |
| More steps before or after one test | `adjust` with `setup` or `teardown` |
| A test that works differently | An own test with `replaces: COM-009` |
| Another way to start the ECU | An own block `ecu.start` with `replaces: <reason>` |
| Not this test | `skip`, with the reason |

Values, lists, adjustments, tests and pipelines can also be written on the web page of the server. What people save
there counts instead of the same part of `project.yaml`. Buses, `writable`, `commands`, `flash`, layers and the bench
files stay here, because a second person has to review them.

## Requirements and release

`projects/demo/requirements/software.csv` and `customers/oem-a/requirements/oem-a.csv` show how an export of the requirements looks.
Their content and their ASILs are invented. In your project, take the export of codebeamer or DOORS.

```
ecu-smoke trace -t platform -p projects/my-ecu/project.yaml                        # which requirement has no test?
ecu-smoke run -t platform -p projects/my-ecu/project.yaml -b benches/<bench>.yaml --release
```

`release` in `project.yaml` says what a build needs before a release, see `docs/release.md` of ecu-smoke-platform.

All tests here have the status `draft`, which is the default. **Review them before you use them for a release**, and write
`status: approved` into each one that is right for your ECUs. The pull request keeps who has approved it.

## New customer

`ecu-smoke new layer customers/oem-b -t platform`. Put in what the specification of the customer says for all its ECUs:
values, lists, the CAN database, and tests that only this customer wants.

## Change a platform test

```
ecu-smoke lint -t platform --ignore references
ecu-smoke run -t platform -p projects/demo/project.yaml -b benches/simulation.yaml --release
python tools/check_defects.py
ecu-smoke spec -t platform -o docs/test-specification.md
```

A new test needs `objective`, `methods` and `design`, and a defect in `tools/check_defects.py` that it finds.

Then raise `version` in `platform/set.yaml`:

| Change | Version |
|---|---|
| A text, or a correction that no project notices | 1.2.0 → 1.2.1 |
| A new test, or a new value with a default | 1.2.0 → 1.3.0 |
| A value with another name or meaning, or a test that is gone | 1.2.0 → 2.0.0 |

Layers and projects say with `needs` and `platform_tests` which versions they accept, such as `">=1.2,<2"`.

Keep out of this repository: passwords, SSH keys, seed-to-key DLLs and software builds.
