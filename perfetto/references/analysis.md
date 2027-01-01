# Query and validate traces

Sources: [stdlib](https://perfetto.dev/docs/analysis/stdlib-docs), [CLI cookbook](https://perfetto.dev/docs/getting-started/command-line-analysis), [Android cookbook](https://perfetto.dev/docs/getting-started/android-trace-analysis). A release archive names the binary `trace_processor_shell`.

## Keep a large trace loaded

```bash
trace_processor server unix --name investigation --daemonize trace.pftrace
trace_processor query --remote investigation --format csv -f trace-health.sql
trace_processor server kill investigation
```

Named sessions need v58.2+ and a POSIX system. Put trace-loading flags on the `server` command, not on `query --remote`. Kill only your own session. On Windows, use one Python `TraceProcessor` context.

## Find tables and modules

Look up the installed schema instead of guessing names:

```sql
SELECT name FROM perfetto_tables ORDER BY name;
SELECT * FROM slice LIMIT 0;
SELECT qualified_name, object_type, short_description
FROM __intrinsic_stdlib_objects
WHERE exposed = 1 AND regexp('startup|frame|memory', summary, 'i')
LIMIT 20;
```

The discovery tables depend on the version; if they are missing, use the docs for that version.

```sql
INCLUDE PERFETTO MODULE slices.with_context;
SELECT id, ts, dur, name, thread_name, process_name, utid, upid
FROM thread_slice
WHERE dur >= 0
ORDER BY dur DESC LIMIT 20;
```

`thread_slice` leaves out async and process tracks. Use `process_slice` or `thread_or_process_slice` for those. Read annotations from `args` through `arg_set_id`.

## Version boundaries

- **v57.1:** older versions silently drop overlapping JSON `"ph":"X"` events. Import such traces again with a newer version.
- **v58.2:** `traceconv` is deprecated in favour of `trace_processor` subcommands; the wrapper still works.
- **v60:** `ATTACH DATABASE` needs `--allow-sql-file-access` (`Config::enable_sql_file_access` when embedded). Attached files are read-only and `VACUUM` fails.
- **v60:** devfreq counters from sys_stats are now on `devfreq_<dev>` tracks of type `linux_device_frequency`. `heap_graph_object.root_type` in ART `.hprof` dumps now starts with `ROOT_`. Old filters return nothing.
- **v60:** failed stack samples are counted. Check them before trusting a profile:

```sql
SELECT name, severity, value FROM stats
WHERE name GLOB 'stack_sample_*' AND value > 0;
```

## Attribute time

- `ts` and `dur` are nanoseconds in the trace clock, not Unix time. Divide by `1e6` for milliseconds.
- `top-cpu.sql` clips scheduler intervals to the window and skips idle threads. It drops unfinished final rows, so it can undercount the end. CPU time can exceed elapsed time when several CPUs run.
- For latency, read `thread_state`. Runnable means waiting for a CPU. A sleeping state does not name the lock or the cause.
- Average counters and states weighted by duration, not per row.

## Modules by question

| Question | Module | Check first |
|---|---|---|
| Startup | `android.startup.startups` | Cold or warm start, and that the whole launch was captured |
| Jank | `android.frames.timeline` | FrameTimeline data exists; separate app and compositor deadlines |
| Binder, ANR | search the stdlib; `android.anrs` | Server and caller threads match |
| CPU samples | `stacks.cpu_profiling` | Sample count, resolved symbols, self versus cumulative |
| RSS and swap | `linux.memory.process` | RSS growth is not proof of a heap leak |
| Native allocations | `android.memory.heap_profile.summary_tree` | Sampling interval; live versus total |
| Java retention | `android.memory.heap_graph.dominator_tree` | Retained versus shallow size, and the retaining path |

## Python

Use `with TraceProcessor(trace=..., config=TraceProcessorConfig(bin_path=...)) as tp:` and read all rows before it closes. `bin_path` is the native binary, not the wrapper. `as_arrow_table()` arrived with v60 and needs `pyarrow`.
