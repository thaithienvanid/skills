# Plugins

Each skill is its own plugin, so it can be installed and switched on or off on its own:

```
plugins/<name>/
  .claude-plugin/plugin.json
  skills/<name>/SKILL.md
  evals/
  README.md
```

The marketplace (`.claude-plugin/marketplace.json`), `npx skills` (`skills.sh.json`) and the MCP servers all read skills from here.
