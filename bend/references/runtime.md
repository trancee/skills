# Runtime targets, parallelism and effects

Sources: [tooling guide](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/guide/GUIDE.md#tooling), [effects ABI](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/guide/EFFECTS.md), [shader and performance guide](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/guide/SHADERS.md).

## Targets

```bash
bend main.bend --check-only  # check only
bend main.bend               # check, then run main
bend main.bend -o app        # native executable
bend main.bend -o app.c      # emit C
bend main.bend -o app.js     # JavaScript; run with bun app.js
bend math.bend -o math.mjs   # ES module for JS callers; exports non-IO defs
bend page.html -o dist       # web page that imports .bend modules
```

- A `main` that returns a value is normalized by the checker, so it says nothing about performance. A `main` that returns IO runs compiled.
- Emitted JS can need Bun, for example for effects that use `bun:ffi`. Do not assume Node works. JavaScript has no graphics or audio.
- Compiled `Nat` arithmetic [stops the program](https://github.com/bendlang/bend/pull/2371) above `2^48 - 1`, although a pure `Nat` law is unbounded.
- Output must not overwrite a source or an imported foreign file. With an effect's `clock.c` present, emit `app.c`.
- On Linux, native windows need X11 headers (`libx11-dev`) and audio needs ALSA headers (`libasound2-dev`).
- To compile emitted C with your own flags, follow the [C build recipe](https://github.com/bendlang/bend/pull/2212).

## Parallel and GPU work

```python
import Base

def pow2(+n: Nat) -> U32:
  match n:
    case 0n:
      1
    case 1n+p:
      a b = pow2(p) pow2(p)
      (a + b : U32)

def main() -> IO(Unit):
  IO.print(U32.show(pow2(16n)))
```

- `a b = f(x) g(y)` forks independent calls. The scheduler assigns each task once, **without work stealing**, so keep both sides balanced. Shared `+` data adds atomic reference counting.
- `pow2(16n)` uses CPU parallelism in a native build. `pow2!(16n)` requests the GPU for that call and its parallel descendants.
- A real GPU build also writes `app.gpu`. Ship it beside `app`.
- Linux looks for CUDA in `CUDA_HOME`, `CUDA_PATH`, `/usr/local/cuda`, then `/opt/cuda`. Without it, the compiler reports that `!` runs on the CPU. Without a usable GPU at run time, `!` can also run on the CPU. Neither validates the GPU.
- Runtime options follow `+RTS`: `--threads 8`, `--gpu 4GB` or `--gpu off`. Put `-RTS` before further application arguments. `IO.args` omits these options and includes argv[0].

## Concurrency and processes

- `IO.fork(T, action)` returns a channel and `IO.join(T, channel)` waits for it. The program ends only after every computation ends; if all the rest are waiting, it is a deadlock.
- `IO.within(T, ms, action)` returns None at the deadline, but the action is **not cancelled**.
- `Process.run(program, args, input, max_output, timeout_ms)` runs an executable without a shell. A nonzero child exit can still be `Done`, so check the child status. A timeout does not kill descendants, and inherited pipes can delay completion until the timeout. It needs glibc 2.34+ on Linux and blocks the JS target.
- A listener on `0.0.0.0` is exposed on every interface; `127.0.0.1` is local.

## JavaScript callers

Import the `.mjs` default object and call a non-IO def, for example `Math.add(40, 2)`. Nat crosses as a number. Constructors are `{$: "Name", field: value}`. Arrays cross **without a copy** and may be updated in place, so clone first if the caller needs the original.

## Custom effects

Read `bend guide effects` and the installed `bend2/effs/` sources. The guide says it is AI-written and awaiting human revision, so test against the installed compiler.

- Declare an `IO(R)` def with quoted `.c` and `.js` imports. The host code must register with `io_eff(CID(Effect.name), host_function)`; the function name alone is not enough.
- C is spliced in after the runtime. Use the current `Term`, `Env`, `IoWork` and constructor IDs. Free buffers on every path.
- An effect that takes a handle normally returns the same open handle beside the result; only the close operation consumes it. Channels are reference-counted, so copy the installed pattern for them.
- Blocking work must leave the event loop: `io_work` for a helper thread, `io_wait_on` for readiness or deadlines, `io_park_on` in JS. The helper callback has no `Env`, so touch runtime terms only on the event-loop side.
- Rebuild after every compiler update.

For an entry with custom foreign code, `--check-only` exits 1 with `SOME PROOFS FAIL` and a dependency report, because foreign definitions cannot be proved. Confirm that this is the only diagnostic; do not ignore the exit status in general.

## Packages and publication

`import 0x<hash>/main.bend as P` fetches content-verified packages, and name/version imports resolve through the hub. Review them before running.

`bend entry.bend --publish` uploads the entry and its imports. `--publish name@version` needs `bend login`, and `bend link` names an existing hash. Publication is public and permanent under the [BendHub terms](https://bend-lang.com/bendai/terms#s18). Without a `LICENSE` file, the guide says MIT-0 applies; adding one later changes the hash and needs a new version. Publish only on explicit request, after the user confirms the files, license and version. Never publish as a smoke test.
