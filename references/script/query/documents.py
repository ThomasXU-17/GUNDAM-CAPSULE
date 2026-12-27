"""Read additional long-form evidence and versioned engineering tables in place."""

import csv

from ..core.database import safe_file


class Documents:
    def datasets(self, *, history=False):
        """Names are portable paths, independently of the machine running the query."""
        groups = ["engineering", "observations", "originals"]
        if history:
            groups.append("archive")
        result = []
        for group in groups:
            for p in sorted((self.data / group).rglob("*.csv")):
                key = p.relative_to(self.data).as_posix()
                with safe_file(self.data, key).open(encoding="utf-8-sig", newline="") as f:
                    result.append(dict(dataset=key, columns=next(csv.reader(f))))
        return result

    def records(self, dataset, *, where=None, text=None, limit=100, history=False):
        """Read the specified CSV. Includes record numbers for reproducible citations."""
        if limit is not None and limit < 0:
            raise ValueError("limit 不能为负")
        available = {r["dataset"]: r["columns"] for r in self.datasets(history=history)}
        if dataset not in available:
            raise ValueError("请使用 datasets 中的相对路径。历史表需另加 --history")
        if isinstance(where, list):
            filters = {}
            for term in where:
                key, sep, val = term.partition("=")
                if not sep:
                    raise ValueError("--where 使用 字段=值")
                filters[key] = val
            where = filters
        where = where or {}
        unknown = set(where) - set(available[dataset])
        if unknown:
            raise ValueError(f"无此字段 {sorted(unknown)}")
        result = []
        count = 0
        with safe_file(self.data, dataset).open(encoding="utf-8-sig", newline="") as f:
            for i, record in enumerate(csv.DictReader(f), 1):
                if not all(record[k] == str(v) for k, v in where.items()):
                    continue
                if text and not any(text.casefold() in v.casefold() for v in record.values()):
                    continue
                count += 1
                if limit is None or len(result) < limit:
                    result.append({"row": i, "data": record})
        return dict(dataset=dataset, total=count, records=result)

    def search(self, text, *, history=False, limit=30):
        """Return line-level matches with citations, with historical work opt-in."""
        if not text.strip() or limit < 1:
            raise ValueError("需要非空关键词和正数 limit")
        archive = {
            row[0] for row in self.conn.execute("SELECT path FROM research WHERE status='archived'")
        }
        groups = ["research", "engineering", "observations", "originals"]
        if history:
            groups.append("archive")
        hits = []
        for group in groups:
            for path in sorted((self.data / group).rglob("*.md")):
                key = path.relative_to(self.data).as_posix()
                if not history and (
                    key in archive
                    or key.startswith(("research/batches/", "research/corrections/examples/"))
                ):
                    continue
                section = ""
                for line, string in enumerate(
                    safe_file(self.data, key).read_text(encoding="utf-8-sig").splitlines(), 1
                ):
                    if string.startswith("#"):
                        section = string.lstrip("# ")
                    pos = string.casefold().find(text.casefold())
                    if pos >= 0:
                        hits.append(
                            dict(
                                path=key,
                                line=line,
                                section=section,
                                excerpt=string[max(0, pos - 55) : pos + len(text) + 95],
                            )
                        )
                        if len(hits) == limit:
                            return hits
        return hits
