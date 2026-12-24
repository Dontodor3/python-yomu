/* Upgraded R8 Part I Python worker (Pyodide 0.27.7).
   Supports:
   - pre-filled line input for input(prompt='') (prints prompt, distinguishes '' vs EOFError)
   - isolated per-run temporary working directory (virtual MEMFS; never touches device files)
   - local module cleanup in sys.modules across runs
   - structured traceback info including source_line excerpt
   Never substitutes a simulated result. */
const runtimeURL = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const harness = `# Executed inside Pyodide (or CPython in unit tests). Caller supplies __lesson_source__ and __lesson_stdin__.
import builtins, contextlib, io, json, os, pathlib, sys, tempfile, traceback

class LimitedStream(io.StringIO):
    def __init__(self, limit=16000):
        super().__init__()
        self.remaining = limit
        self.truncated = False
    def write(self, text):
        text = str(text)
        super().write(text[:self.remaining])
        if len(text) > self.remaining:
            self.truncated = True
        self.remaining = max(0, self.remaining - len(text))
        return len(text)
    def result(self):
        return self.getvalue() + ('\\n[出力の上限に達しました]' if self.truncated else '')

def _split_stdin(raw):
    if not raw:
        return []
    # Preserve explicit empty lines; drop a single trailing newline if present.
    s = raw.replace('\\r\\n', '\\n').replace('\\r', '\\n')
    if s.endswith('\\n'):
        s = s[:-1]
    return s.split('\\n')

def run_lesson(source, stdin_text=''):
    out, err = LimitedStream(), LimitedStream()
    error = None
    files = []
    source_lines = source.replace('\\r\\n', '\\n').replace('\\r', '\\n').split('\\n')
    stdin_lines = _split_stdin(stdin_text)
    stdin_pos = 0

    def lesson_input(prompt=''):
        nonlocal stdin_pos
        if prompt:
            out.write(str(prompt))
        if stdin_pos >= len(stdin_lines):
            raise EOFError('EOF when reading a line（事前入力の行が足りません。入力欄に1行ずつ値を入れてください。）')
        line = stdin_lines[stdin_pos]
        stdin_pos += 1
        return line

    prev_cwd = os.getcwd()
    prev_path = list(sys.path)
    prev_modules = set(sys.modules.keys())

    with tempfile.TemporaryDirectory(prefix='yomu_run_') as tmpdir:
        tmp_resolved = pathlib.Path(tmpdir).resolve()
        os.chdir(tmpdir)
        sys.path.insert(0, str(tmp_resolved))
        namespace = {
            '__name__': '__main__',
            '__builtins__': dict(vars(builtins), input=lesson_input),
        }
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                exec(compile(source, '<教材コード>', 'exec'), namespace)
        except BaseException as exc:
            frames = traceback.extract_tb(exc.__traceback__)
            frame = next((f for f in reversed(frames) if f.filename == '<教材コード>'), None)
            line = getattr(exc, 'lineno', None) if isinstance(exc, SyntaxError) else (frame.lineno if frame else None)
            src_line = None
            if isinstance(line, int) and 1 <= line <= len(source_lines):
                src_line = source_lines[line - 1]
            error = {
                'type': type(exc).__name__,
                'line': line,
                'source_line': src_line,
                'message': str(exc)[:2000],
            }
        finally:
            os.chdir(prev_cwd)
            sys.path[:] = prev_path
            for mod_name in list(sys.modules.keys()):
                if mod_name in prev_modules:
                    continue
                mod = sys.modules.get(mod_name)
                mod_file = getattr(mod, '__file__', None)
                if not mod_file:
                    continue
                try:
                    if str(pathlib.Path(mod_file).resolve()).startswith(str(tmp_resolved)):
                        sys.modules.pop(mod_name, None)
                except Exception:
                    pass
            # Snapshot files created inside the isolated virtual directory.
            created = sorted(p for p in tmp_resolved.rglob('*') if p.is_file())
            for p in created[:10]:
                rel = p.relative_to(tmp_resolved).as_posix()
                try:
                    raw = p.read_bytes()
                    size = len(raw)
                    preview = raw[:400].decode('utf-8', errors='replace')
                    if size > 400:
                        preview += '…（省略）'
                except Exception:
                    size = 0
                    preview = ''
                files.append({'path': rel, 'bytes': size, 'preview': preview})

    return {
        'stdout': out.result(),
        'stderr': err.result(),
        'error': error,
        'files': files,
        'stdin_used': stdin_pos,
        'stdin_total': len(stdin_lines),
        'version': sys.version.split()[0],
    }

json.dumps(run_lesson(__lesson_source__, __lesson_stdin__), ensure_ascii=False)
`;
let runtime, busy = false;
self.onmessage = async ({ data }) => {
  if (busy || typeof data.code !== 'string') return;
  busy = true;
  const id = data.id;
  try {
    if (!runtime) {
      importScripts(runtimeURL + 'pyodide.js');
      runtime = await loadPyodide({ indexURL: runtimeURL });
    }
    self.postMessage({ id, kind: 'ready' });
    const globals = runtime.toPy({});
    try {
      globals.set('__lesson_source__', data.code);
      globals.set('__lesson_stdin__', typeof data.stdin === 'string' ? data.stdin : '');
      const result = JSON.parse(runtime.runPython(harness, { globals }));
      self.postMessage({ id, kind: 'result', result });
    } finally {
      globals.destroy();
    }
  } catch (error) {
    runtime = undefined;
    self.postMessage({ id, kind: 'unavailable', message: String(error.message || error).slice(0, 500) });
  } finally {
    busy = false;
  }
};
