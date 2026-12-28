# ECU smoke test assets

Tests, project data and bench files for `ecu-smoke-platform`.

| Folder | Content |
|---|---|
| `platform/` | The 47 tests that all projects share: BASE, COM, FM (Failure Management) and DIAG |
| `projects/demo/` | Complete example that runs on the simulated ECU |
| `projects/template/` | Start of a new project |
| `projects/demo/pipelines/` | Example of a pipeline, to paste into the web page |
| `benches/` | `simulation.yaml` needs no hardware, `example.yaml` shows a real bench |
| `docs/test-specification.md` | All tests in words. Generated from the test files |
| `tools/check_defects.py` | Breaks the simulated ECU in 22 ways and checks that the tests find it |

## New project

1. Copy `projects/template` and `benches/example.yaml`.
2. Fill in the project data. Which variables, messages and limits to use is the decision of the engineer.
3. `ecu-smoke validate -t platform -p projects/<name>/project.yaml -b benches/<bench>.yaml` names what is
   missing.
4. Put own tests into `projects/<name>/tests`, with an own prefix in the ID.

Platform tests stay the same for all projects. To change one, copy it under an own ID and add the
platform test to `skip` with the reason.

Tests, values, lists and pipelines can also be written on the web page of the server. What people save there counts
instead of the values and lists in `project.yaml`. Buses, `writable`, `commands`, `flash` and the bench files stay here,
because a second person has to review them.

## Change a platform test

```
ecu-smoke run -t platform -p projects/demo/project.yaml -b benches/simulation.yaml
python tools/check_defects.py
ecu-smoke spec -t platform -o docs/test-specification.md
```

Then raise `version` in `platform/set.yaml`.

Keep out of this repository: passwords, SSH keys, seed-to-key DLLs and software builds.
