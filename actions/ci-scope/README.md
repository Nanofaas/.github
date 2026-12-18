# Change selection for NanoFaaS

Run after checkout with at least two commits. Pin this action by full commit.
Use `run-name: CI ${{ github.sha }}` and grant the planning job only
`contents: read` and `actions: read`. Keep release qualification separate.

The action checks new inline local Markdown links and emits one of four scopes.

- `docs` covers the root README, migration notes and descriptive Markdown under docs.
- `run` supplies the base SHA to the component's own selector.
- `full` leaves the base empty. This includes tags, manual dispatch, absent or empty diffs, test inputs declared by the consumer and changes to fenced examples or example directories.
- `reused` is possible only on a push to main. It requires a successful pull request run of the same workflow from the same repository. The title identifies the GitHub merge commit. Its parents must be the exact previous main revision and tested PR head, and its Git tree must equal the checked-out tree. Missing evidence, including inaccessible commits or a failed API call, leaves verification enabled.

Always require a successful planning job. A required check should accept planned exclusions only for explicitly recognized scopes. Keep merge-specific checks active. Never publish from PR artifacts.
