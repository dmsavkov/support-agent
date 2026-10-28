"""LongMemEval date parsing. The machine clock is never used."""

from datetime import datetime


def parse_lme_date(value: str) -> datetime:
    """Parse ``2023/04/10 (Mon) 23:07`` into a naive datetime."""
    return datetime.strptime(value[:10] + " " + value[-5:], "%Y/%m/%d %H:%M")


def render_lme_date(value: str) -> str:
    """Render ``2023/04/10 (Mon) 23:07`` as ``2023-04-10 (Mon)``."""
    return value[:10].replace("/", "-") + " " + value[11:16]
