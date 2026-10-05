"""Resolve historical filenames without modifying any certificate bytes or arithmetic."""
import builtins
import io
import json
import os

if os.environ.get('CLOUD_PATH_MAP'):
    with builtins.open(os.environ['CLOUD_PATH_MAP'], encoding='utf-8') as stream:
        _aliases = sorted(json.load(stream).items(), key=lambda item: -len(item[0]))

    def _resolve(value):
        if isinstance(value, int) or value is None:
            return value
        try:
            path = os.fspath(value)
        except TypeError:
            return value
        binary = isinstance(path, bytes)
        text = os.fsdecode(path)
        for old, new in _aliases:
            if text == old or text.startswith(old + '/'):
                text = new + text[len(old):]
                break
        return os.fsencode(text) if binary else text

    def _wrap(function, positions=(0,)):
        def wrapped(*args, **kwargs):
            values = list(args)
            for index in positions:
                if index < len(values):
                    values[index] = _resolve(values[index])
            for key in ('file', 'path', 'src', 'dst'):
                if key in kwargs:
                    kwargs[key] = _resolve(kwargs[key])
            return function(*values, **kwargs)
        return wrapped

    builtins.open = _wrap(builtins.open)
    io.open = _wrap(io.open)
    for _name in ('stat', 'lstat', 'listdir', 'scandir', 'mkdir', 'rmdir', 'remove', 'unlink', 'readlink', 'chmod', 'utime'):
        if hasattr(os, _name):
            setattr(os, _name, _wrap(getattr(os, _name)))
    for _name in ('rename', 'replace'):
        setattr(os, _name, _wrap(getattr(os, _name), (0, 1)))
