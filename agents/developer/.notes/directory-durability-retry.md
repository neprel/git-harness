---
type: Lesson
title: Visible directories do not prove durable directory entries
description: An interrupted mkdir/fsync attempt can leave ancestors visible, so a restarted first-publication retry cannot flush only directories it just created.
generated:
  by: developer/1
  at: "2026-12-26T11:32:29.246890+00:00"
x-workspace-sources:
  - {task: TASK-110, revision: 5a013fae3130de97ec4aea40482efdc28afbe1ff, path: works/src/git_harness/history.py}
  - {task: TASK-110, revision: 5a013fae3130de97ec4aea40482efdc28afbe1ff, path: works/tests/unit/test_history_store.py}
---

Creating a nested directory and then failing its parent-directory fsync can leave every pathname visible. A later process sees no missing directories, but that observation does not establish that their parent entries became durable. Flushing only the leaf and its parent on retry can publish a success record before an older newly created ancestor was flushed. TASK110 reproduced the missed retry with a new HistoryStore instance after injected failure.

Before the first publication, establish the needed directory/ancestor durability with the existing filesystem primitives on every retry. Do not add a persistent created-directory progress marker. Keep failure before the opt-in record and retain data on uncertain later publication. The selected implementation flushes the ordinary ancestor chain bottom-up only while no index exists. This is controlled POSIX file/failure-order evidence, not a power-loss simulation, Native-client qualification or a universal filesystem guarantee.
