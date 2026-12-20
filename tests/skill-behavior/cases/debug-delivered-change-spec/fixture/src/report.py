import csv
import io


def download(rows):
    """Return (body_bytes, content_type) for a finished report."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    for row in rows:
        writer.writerow(row)
    return buf.getvalue().encode("utf-8"), "text/csv; charset=utf-8"
