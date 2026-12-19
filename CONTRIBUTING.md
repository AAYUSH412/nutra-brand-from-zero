# Contributing

## Reporting a rule problem

Open an issue titled "Rule: <short description>" with the rule file, the line, what you think is
wrong, and a link to the **official** text (FSSAI PDF, Gazette, India Code). Rule changes are
never merged without a source and section number.

## Development

```bash
tools/dev.sh sync       # copy shared/ into each skill (edit shared/ only, never the copies)
tools/dev.sh test       # unit tests (Python standard library)
tools/dev.sh check      # sync check + plugin limits + claude plugin validate
tools/dev.sh data       # rebuild shared/data/*.json from references
tools/dev.sh render     # build and render the example label
```

Rules for changes:
- Scripts use the Python 3.9 standard library (one Node 22 script). No dependencies.
- No file over 256 KiB (fonts and images excepted), no PDFs or other binaries in the plugin
  folder, no symlinks.
- Every new claims pattern needs a positive and a negative test.
- Test fixtures are invented products with fake licence numbers (`00000000000000`) and addresses.
  Never commit real business data.
