"""Escaped report exports from deterministic engine results."""
import csv
import html
import io
import json


def render(data, format):
    if format == "json":
        return json.dumps(data, indent=2, sort_keys=True)
    if format == "html":
        return "<!doctype html><meta charset=utf-8><title>FinOps report</title><h1>Financial analysis</h1><pre>" + html.escape(json.dumps(data, indent=2)) + "</pre>"
    if format == "markdown":
        return "# Financial analysis\n\n<pre>" + html.escape(json.dumps(data, indent=2)) + "</pre>\n"
    if format == "csv":
        stream = io.StringIO(newline="")
        writer = csv.writer(stream)
        writer.writerow(["field", "value"])
        for key, value in data.items():
            values = [str(key), json.dumps(value, ensure_ascii=True)]
            writer.writerow(["'" + v if v.startswith(("=", "+", "-", "@", "\t", "\r")) else v for v in values])
        return stream.getvalue()
    raise ValueError("Unsupported export format")
