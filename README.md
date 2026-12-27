# learn.asumics.online

Free written lessons (and, later, videos) from the courses on the Ashesi MSc in Intelligent Computing Systems, made by the class of 2028. Live at https://learn.asumics.online.

## Run it locally

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/mkdocs serve        # http://127.0.0.1:8000
.venv/bin/python check.py     # lesson rules
.venv/bin/pytest -q
```

Adding a lesson: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Lesson text is [CC BY 4.0](LICENSE). Code (scripts, config) is [MIT](LICENSE-CODE).
