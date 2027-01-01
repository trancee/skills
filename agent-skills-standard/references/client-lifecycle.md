# Add skill support to a client

Source: [client integration guide](https://agentskills.io/client-implementation/adding-skills-support).

1. **Discover.** Scan `.agents/skills/` in the project and user scope, plus the client's own directory. Limit roots, depth, file count and size. Skip version control, dependencies, caches and build output.
2. **Check trust before exposure.** A cloned repository can contain skills. Show none of their text, including descriptions, to the model until the user trusts the project.
3. **Parse.** Use a real YAML parser, strict first. Allow a fallback only for a known compatibility problem, and report it. Skip a package that cannot be parsed or has no description.
4. **Resolve duplicates.** Use the declared `name` and a fixed order, project before user. Never depend on filesystem order. Report the winner and the shadowed paths.
5. **Disclose.** At startup show only name, description and a location or ID. Leave out disabled and invalid skills. With no skills, leave out the skill instructions and tool too.
6. **Activate.** Let the model read the file, or give it a tool whose argument is an enum of known names. Also let the user activate a skill directly. Return the package directory with the text, or relative paths cannot work. Keep `compatibility` visible.
7. **Load resources on demand.** Resolve paths against the package directory, follow symlinks, then check that the result is still inside. Loading a skill must not bypass the normal sandbox and approvals.
8. **Keep active skills through context compaction.** Mark skill text so that the context manager can recognize it, and do not load the same skill twice.
9. **Refresh.** Define when changes are noticed, and give the user a way to list, reload, disable and diagnose skills.

## Test these cases

Malformed YAML, missing description, duplicate names, untrusted project, empty catalog, a resource path or symlink that leaves the package, and a skill added, changed or deleted while the client runs. Each needs a visible diagnostic, and rejected content must never reach the model.
