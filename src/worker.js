
      /* Adapted from Work published dist/python-worker.js (Pyodide 0.27.7).
         Build embeds the Python harness here. Never substitutes a simulated result. */
      const runtimeURL='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
      const harness="# Executed inside Pyodide, not on a server. The caller supplies __lesson_source__.\nimport builtins, contextlib, io, json, traceback, sys\n\nclass LimitedStream(io.StringIO):\n    def __init__(self):\n        super().__init__()\n        self.remaining = 16000\n        self.truncated = False\n    def write(self, text):\n        super().write(text[:self.remaining])\n        if len(text) > self.remaining:\n            self.truncated = True\n        self.remaining = max(0, self.remaining - len(text))\n        return len(text)\n    def result(self):\n        return self.getvalue() + ('\\n[出力の上限に達しました]' if self.truncated else '')\n\ndef unsupported_input(*args, **kwargs):\n    raise RuntimeError('この実験室は input() による対話入力に未対応です。コード内で値を設定してください。')\n\ndef run_lesson(source):\n    out, err = LimitedStream(), LimitedStream()\n    error = None\n    namespace = {'__name__': '__main__', '__builtins__': dict(vars(builtins), input=unsupported_input)}\n    try:\n        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):\n            exec(compile(source, '<教材コード>', 'exec'), namespace)\n    except BaseException as exc:\n        frames = traceback.extract_tb(exc.__traceback__)\n        frame = next((f for f in reversed(frames) if f.filename == '<教材コード>'), None)\n        line = getattr(exc, 'lineno', None) if isinstance(exc, SyntaxError) else (frame.lineno if frame else None)\n        error = {'type': type(exc).__name__, 'line': line, 'message': str(exc)[:2000]}\n    return {'stdout': out.result(), 'stderr': err.result(), 'error': error, 'version': sys.version.split()[0]}\n\njson.dumps(run_lesson(__lesson_source__), ensure_ascii=False)\n";
      let runtime, busy=false;
      self.onmessage=async ({data})=>{
       if(busy||typeof data.code!=='string')return;
       busy=true;const id=data.id;
       try {
        if(!runtime){importScripts(runtimeURL+'pyodide.js');runtime=await loadPyodide({indexURL:runtimeURL});}
        self.postMessage({id,kind:'ready'});
        const globals=runtime.toPy({});
        try{
         globals.set('__lesson_source__',data.code);
         const result=JSON.parse(runtime.runPython(harness,{globals}));
         self.postMessage({id,kind:'result',result});
        }finally{globals.destroy();}
       }catch(error){runtime=undefined;self.postMessage({id,kind:'unavailable',message:String(error.message||error).slice(0,500)});}
       finally{busy=false;}
      };
    