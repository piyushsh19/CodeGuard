Tests for CodeGuard itself (the agent code), not to be confused with
`sandbox_repo/`, which is the fake target repo CodeGuard operates *on*.

Start adding real tests here from Phase 1 onward — e.g. test that the
`read_file` tool handles a missing path without crashing.
