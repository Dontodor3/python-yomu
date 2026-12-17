from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from safe_io import collect

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    source, output = root / 'input.csv', root / 'result.json'
    data = b'quantity\n4\n7\n'
    source.write_bytes(data)
    original_open = Path.open
    class BrokenWriter:
        def __init__(self, real): self.real = real
        def __enter__(self): return self
        def __exit__(self, *args): return self.real.__exit__(*args)
        def write(self, payload):
            self.real.write(payload[:4])
            raise OSError('injected write failure')
    def injected(path, *args, **kwargs):
        real = original_open(path, *args, **kwargs)
        if path == output and args and args[0] == 'x': return BrokenWriter(real)
        return real
    with patch.object(Path, 'open', injected):
        try: collect(root)
        except OSError as err: assert str(err) == 'injected write failure'
        else: raise AssertionError('write failure not propagated')
    assert source.read_bytes() == data and not output.exists()
print('PASS injected write failure; source unchanged; partial output removed')
