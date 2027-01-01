# Installation, modeling and execution

## Installation

Baseline: [Maude3.5.1](https://github.com/maude-lang/Maude/releases/tag/Maude3.5.1), commit `7269fc720072a2cd8b7222736721ba26dd3752b2`, with the [July 2025 manual](https://maude.cs.illinois.edu/manual/). Full Maude and the analysis extensions are versioned separately.

- Release archives cover Linux x86_64, macOS x86_64 and macOS arm64. There is no Linux arm64 archive. On Windows, upstream recommends WSL. Distribution packages can lag.
- SHA-256 of `Maude-3.5.1-linux-x86_64.zip`: `72ed1ca87e3b3d0dfc6ee1436baf154bf04c45ff97d521bec040c5e8dfc8f92c`.
- Keep `prelude.maude`, `model-checker.maude` and the other library files beside the executable.

Lookup order differs by file:

| File | Order |
| --- | --- |
| Prelude | `MAUDE_LIB`, executable directory, current directory |
| `load` / `in` | current directory, `MAUDE_LIB`, executable directory |

Relative paths follow the interpreter's working directory. Write file extensions explicitly in automation.

Sources: [Ch. 2](https://maude.cs.illinois.edu/manual/maude-manualch2.html), [Appendix A](https://maude.cs.illinois.edu/manual/maude-manualap1.html).

## Modules and signatures

`fmod ... endfm` holds data and equations, `mod ... endm` adds rewrite rules, and `smod ... endsm` adds strategies. Statements and analysis commands end with a **space and a period**. Module end keywords, `load` and `quit` do not.

- `parse in MODULE : term .` separates parse problems from evaluation. Disambiguate with parentheses or `(term).Sort`. Lower `prec` numbers bind tighter.
- `protecting M .` promises that the imported data is unchanged. Maude does not check the promise. Use `including` when a wrapper changes the imported sorts, for example when it puts a state sort below `State`.
- Parameterized theories and views carry semantic obligations; see [Ch. 7](https://maude.cs.illinois.edu/manual/maude-manualch7.html).

## Equations and rules

- Declare associativity, commutativity and identity as attributes, for example `[assoc comm id: empty]`. Written as an equation, `eq f(X,Y) = f(Y,X) .` loops.
- With identity, a pattern can match an empty component. Inspect the matches instead of assuming the textual structure.
- Use `ceq ... if ... .` for conditional equations; `eq ... if ...` is invalid.
- Equations must be ground confluent, terminating and sort-decreasing modulo the axioms. Rules must be ground coherent with them: normalization must not remove a possible transition. Rules themselves need not terminate.
- Conditions run left to right, and can bind new variables only through matching or rewrite conditions.

| Attribute | What it does not do |
| --- | --- |
| `nonexec` | Removes a statement from default execution, not from the theory |
| `owise` | Applies to equations only, not to rules |
| `frozen` | Blocks rules below an argument, but not equations |
| `strat` | Controls equation evaluation, and can make it incomplete |

Do not add one of these just to make a run terminate.

Sources: [Ch. 3](https://maude.cs.illinois.edu/manual/maude-manualch3.html), [Ch. 4](https://maude.cs.illinois.edu/manual/maude-manualch4.html), [Ch. 5](https://maude.cs.illinois.edu/manual/maude-manualch5.html).

## Commands

| Command | What it exercises |
| --- | --- |
| `reduce in M : t .` | Equations and memberships only; ignores rules |
| `rewrite [20] in M : t .` | One rule-fair run of at most 20 rule applications |
| `frewrite [20, 1] in M : t .` | One rule- and position-fair run, not all paths |
| `search [1, 10] in M : initial =>* pattern .` | Breadth-first; one solution, depth at most 10 |
| `match in M : pattern <=? subject .` | Matching substitutions; `xmatch` allows extension |
| `show module M .` | The module's statements |
| `set trace on .` | Every equation and rule step; very verbose |

- Always write `in M :`. The current module changes after each load.
- A result at the step bound need not be final. `continue n .` resumes the preceding computation only, and another command can replace it.

For batch runs, supply the command file with `quit`, and pass `-no-banner -no-ansi-color -no-wrap`. `-batch` only disables Ctrl-C handling; it does not stop on a malformed command.

Source: [debugging, Ch. 21](https://maude.cs.illinois.edu/manual/maude-manualch21.html).
