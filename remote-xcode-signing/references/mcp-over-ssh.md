# Xcode MCP over SSH

| Server | Needs | Signing |
|---|---|---|
| Apple `xcrun mcpbridge` | Xcode running in the remote user's GUI session, project open, access allowed | uses the project's settings and the Mac's keychain |
| MobileBuildMCP 2.7.1 (was XcodeBuildMCP) | Xcode 16+, macOS 14.5+, Node 18+ for npm | cannot set up signing or manage profiles |

Neither replaces direct `xcodebuild` for archive and export. In a check of MobileBuildMCP 2.7.1 with the `project-discovery`, `device` and `utilities` workflows, no archive or export tool was listed.

The configurations below follow the documented local setup, carried over SSH. They have not been run against a real remote Mac.

## Rules for both

- Use `ssh -T`. A PTY, login banner or `echo` in a shell profile corrupts the protocol on stdout.
- Paths are paths on the Mac. The client's `env` block does not cross SSH, so set variables in the remote command.
- The server has every right the remote user has. Do not expose it on a network port.

## Apple bridge

1. On the Mac: Xcode > Settings > Intelligence > Model Context Protocol > "Allow External Agents to Use Xcode Tools". Choose "While Xcode is Open". "Always" needs separate approval; "Never" turns it off.
2. Open the project in Xcode. Apple's [guide](https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode) requires this before prompting.
3. Configure the client:

```json
{
  "mcpServers": {
    "remote-xcode": {
      "command": "ssh",
      "args": [
        "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ForwardAgent=no",
        "build-mac",
        "/usr/bin/env DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer' /usr/bin/xcrun mcpbridge"
      ]
    }
  }
}
```

The Xcode 27.0 notes described a preview without an open project (`xcrun mcp-server`). The current guide does not mention it, so do not build on it.

## MobileBuildMCP

Install a pinned `mobilebuildmcp@2.7.1` ([source](https://github.com/getsentry/MobileBuildMCP)) and find its path on the Mac. Old `XcodeBuildMCP` package, variable and config names do not work with it.

```json
{
  "mcpServers": {
    "remote-mobilebuild": {
      "command": "ssh",
      "args": [
        "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ForwardAgent=no",
        "build-mac",
        "/usr/bin/env DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer' MOBILEBUILDMCP_SENTRY_DISABLED=true MOBILEBUILDMCP_CWD='/Users/ci/Projects/MyApp' MOBILEBUILDMCP_ENABLED_WORKFLOWS='simulator' /opt/homebrew/bin/mobilebuildmcp mcp"
      ]
    }
  }
}
```

- `MOBILEBUILDMCP_SENTRY_DISABLED=true` turns off telemetry. It must be set on the Mac.
- `simulator` is the default workflow. Add `device` only for approved hardware. A simulator build says nothing about device signing.
- `.mobilebuildmcp/config.yaml` and session defaults can override these variables.
- Its README says build wrappers may skip Swift macro validation. That weakens supply-chain checks; review it before release builds.
- In 2.7.1, `env` and `testRunnerEnv` are arrays of `{"key": ..., "value": ...}`, and `xcode_ide_call_tool.arguments` is a JSON string. Read `tools/list` for the rest.
