"""File names for B&B node ids: ids grow by two characters per level and exceed NAME_MAX (255 bytes)
around depth 110.  Short ids are used unchanged (backwards compatible with existing runs); long ids
become a readable prefix plus a SHA-256 digest of the full id (the id itself stays in events.jsonl
and inside every certificate)."""
import hashlib


def fname(nid, limit=120):
    if len(nid) <= limit:
        return nid
    return nid[:40] + '~' + hashlib.sha256(nid.encode()).hexdigest()[:32]
