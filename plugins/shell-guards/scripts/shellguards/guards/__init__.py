"""The guards. Each module has NAME, CHECKS (check id -> one line) and check(ctx) -> [Finding]."""

from . import (bare_cd, broad_search, destructive, heredoc_code, pipe_exit_code,
               write_outside_workspace, zsh_wordsplit)

ALL = [pipe_exit_code, zsh_wordsplit, bare_cd, broad_search, heredoc_code, destructive,
       write_outside_workspace]
