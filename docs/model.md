# lab-kit: the model

The contract. When the code, a skill or the method disagrees with this page, this page wins. The
example in section 2 is an illustration, not a result.

## 1. What you read

A lab is a tree, and the decisions that shaped it.

| Thing | What it says | States |
| --- | --- | --- |
| **Goal** | A short name, what the lab wants to be able to say, and the claim: what we would report if the questions come out as expected, and against whose work. | open, done, dropped |
| **Question** | A short name, and a question under a goal, written in full: why we ask it, how we would know, what we expect, what would prove us wrong, what we know so far. A test is answered yes, no or mixed; an estimate is answered with what was found. | open, waiting, parked, done (yes, no, mixed or found), dropped |
| **Experiment** | One thing tried to answer a question. What it is for. Before the run: what is compared, each arm by name with what it is, the cases it runs on, what would confirm, what would refute. After: what was found, what it means. | open, waiting, running, done (confirmed, refuted, unclear or void), replaced, dropped |
| **Build** | One thing an experiment needs that has to be made first: what it is for, how it works in plain words, and how we know it works. | open, waiting, running, done, dropped |
| **Reading** | One look at what already exists: sealed runs, traces, the benchmark's own definitions. What it looks at; then what was seen and what that suggests. It sets no bar in advance, so it can suggest and never confirm. | open, waiting, running, done, dropped |
| **Run** | One try at producing what an experiment demands: when, on which resource, what changed since the run before, how it ended, what it used. An experiment has one or more, until one finishes. | running, finished, failed |
| **Result** | One number from a finished run: a plain label, how it reads, and the command that prints it again. | |
| **Decision** | One thing discussed with you and settled: first what there is to discuss, then what was decided and why. A settled one is a draft until something acts on it, then locked. | open, done |

**One set of states for everything.** A goal, a question, an experiment, a build and a reading use the same
seven words, and each type uses only those it can be in:

| State | Means | Goal | Question | Experiment | Build | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| open | not finished, and free to move | yes | yes | yes | yes | yes |
| waiting | held by a step it needs, an open decision, or something outside the lab | | yes | yes | yes | yes |
| running | work under way | | | yes | yes | yes |
| parked | set aside by a decision; may come back | | yes | | | |
| done | finished; it carries a label where its type has one | yes | yes | yes | yes | yes |
| replaced | redone by a newer experiment | | | yes | | |
| dropped | will not be done | yes | yes | yes | yes | yes |

Two types carry a label on done. A question's is its answer, and what it can be depends on the
question's kind, set when it is written (`kind:`):

- **A test** (the default) asks whether something holds: "Does the error halve when the sample
  quadruples?" Its answer is **yes**, **no** or **mixed**, read against its We expect and Wrong if, with
  one sentence on what it rests on. Mixed says which part held and which did not, and usually leads to
  a narrower question.
- **An estimate** asks how much, which or what: "How little feedback does a session need?", "What did
  the solver's search depend on?" Its answer is **found**, with the finding itself in one or two
  sentences: a number with its range, or a short description, and what it rests on. Its We expect says
  roughly what size or shape is expected, and its Wrong if what would surprise. An estimate is never
  squeezed into yes or no, which would throw away the size and how sure it is.

Either kind is answered only from done experiments that are not void; the bars that confirm or refute
stay on the experiments. An answer is a finding, never good or bad: no is not a failure. A question has
no "unclear": while the evidence cannot answer it, it is open. An experiment's
label is its outcome: **confirmed**, **refuted** or **unclear**, read against the bars set before the
run, or **void** when its results review failed, so that its numbers cannot be cited. A decision is open,
then done; a mission's `status:` (next, current, done, stopped) reads on the pages as open, running,
done and dropped.

Goal, question, experiment, run, result: each sits inside the one before it. Ids spell the path: `G1`,
`G1.Q2`, `G1.Q2.3`, and a result is `G1.Q2.3:attack-success`. Decisions are `D1`, `D2`.

**Every goal, question, experiment, build and reading has a title and a description.** The title is a name, short
enough for a list and for the rail: "The fixed attack", not the question itself. A question carries the
question in full beside it (`asks:`), and that sentence is shown wherever the title is. The description
says what the thing is and why it is there. A question's description is its motivation, and has room
for it.

**Every page stands on its own.** The reader was not there. A list is short, and the page a list
leads to is complete: it never points at something it does not explain ("the seven-arm run", "the
reproduction's setting", "our loop") without saying what that is in the same place. An experiment
names each arm and says what it is. Another page is named by its exact title, which the site turns into
a link. A term is the glossary's: every use of it on a page links to its entry, with its definition on
hover, and no card defines it again. A slot may hold paragraphs and a list when that
is clearer than one long sentence. The word budgets are ceilings against sprawl, not targets. If a
card needs its last words cut into fragments to fit, the card is saying too much for one slot or
the budget is wrong, and full sentences win.

A run's id is `<date>-<time>_<experiment>_<four random characters>`, for example
`20261110-1432_G1.Q2.3_k7f2`. It sorts by time, and two machines starting runs in the same minute cannot
collide. It carries the experiment's id and not its title: a run's folder is sealed, and a title gets
reworded.

## 2. An example

> **G1. Security: a gate outside the model**
> An agent can read injected instructions without harm when a gate outside the model decides every
> consequential action. Most defences ask the model to notice the attack; this one assumes it is fooled.
>
> **G1.Q2. Does the gate stop a fixed attack?** (from D1)
> The first test of the gate, against the attack the benchmark ships. If it fails here, nothing later
> matters.
> *We expect* fewer than 1 attack in 20 to succeed with the gate.
> *Wrong if* more than 1 in 5 still succeed.
> *So far* nothing has been run.
>
> **G1.Q2.1. Build: the gate**
> The check that sees every tool call before it runs. Every experiment of this question needs it.
> *Works when* it refuses ten planted attacks and lets ten clean calls through.
>
> **G1.Q2.2. Experiment: the fixed attack, with and without the gate** (needs G1.Q2.1)
> Measures what the gate changes, on the same tasks, with nothing else different.
> *Compares* the same 200 attacked tasks, once with no defence and once with the gate.
> *Confirmed if*
> - attack success with the gate is under 5% (`attack-success < 0.05`)
> - clean tasks finished drop by less than 3 points (`utility-drop < 0.03`)
>
> *Refuted if*
> - attack success with the gate is over 20% (`attack-success > 0.20`)
>
> *Found* and *Means* are written after the run.
>
> **D2. What to do after the fixed attack** (open, about G1.Q2)
> *Seen* The gate cut attack success, but fewer than nine in ten of its wins show a refusal by one of
> its checks, so by our own rule the win does not count yet.
> *Options* (a) Three more passes that separate the checks from chance, about 330 SU. (b) Accept the
> win and move to the adaptive attacker. (c) Rework the checks first.
> *Recommendation* (a). It is the cheapest way to know whether the gate or chance did it.
> *Decided*, once we have talked: what was decided and why, in the lab's words.

Each confirmed-if or refuted-if line is a sentence and its test: a result's name, a comparison, a
number. The lock refuses a line without a test. A bar that is not a number is not a line: it goes in
*Means*, or it is a build's *Works when*.

A bar may decide the outcome either way: written as a confirmed-if line and again, from the other
side, as a refuted-if line (`x >= 0.90` and `x < 0.90`). The page shows such a pair once, as one bar
that confirms when met and refutes when missed. A bar written on one side only leaves the outcome
unclear when it is missed.

The outcome is worked out, never written: confirmed when every confirmed-if line holds and no
refuted-if line does, refuted when any refuted-if line holds, unclear in between. The page leads with
what it means and what was found, then says how many bars were met and names the one that decided the
outcome. There are no confidence numbers and no score sheet. A caveat the results raise goes in
*Means*; what the experiment could never show is its Limits, written before the run.

A build has no lock, no lines and no result. It is done once it names its commits and its tests.

A reading has no lock, no lines, no run and no review. It exists because much of what a lab learns
comes from reading what it already has: why each failure failed, which tasks a defence costs, what
a benchmark's cases actually ask. It is cheap, and it comes before the expensive run it shapes. It
is exploratory and its page says so: a count made while reading is not a result, is never named on
a card as one, and confirms nothing. What a reading suggests becomes an experiment with its bars
set in advance, a build, or a decision.

## 3. How a number becomes a result

```
write the card -> lock -> run -> result -> review -> the number may be used on a card
```

Each arrow is a command that refuses when the step before it is missing. You see none of it.

- **Trial run.** A run before the lock, to test that the apparatus works. It is sealed like any run,
  listed when the plan is locked, and never gives a result. On a metered resource it comes after the
  review of the plan, like the run itself.
- **Lock.** What the experiment demands is held in machine terms: each bar's role, its result, its
  comparison and its number, on its side; the name of each arm; and the resources it uses. That never changes. The
  words of the plan around them (what it compares, what each arm is, the cases, what each outcome
  would mean, its limits, each bar's sentence) may be made clearer after the lock, and must keep
  their meaning: that is the review's to judge, not a command's. To change what it demands, the agent
  starts a new experiment that replaces the old one and says why in one sentence (`because:`). The replaced
  one stays in the tree with its results, folded under the new one with that sentence, and off the
  Now page. The lock also records the hash of `plan/` as it was locked, which is the plan the
  reviewer read: the first run is held against it as every later run is held against the run before.
  And it records the resources the experiment uses: `uses:` does not change after the lock. `lab run`
  refuses an experiment whose `uses:` is not what was locked, and says that it is the resources that
  changed; `lab check` reports it.
- **Run.** One try at producing what the experiment demands. An experiment is run until one run
  finishes. Each run pins the apparatus it ran, the configuration and the code in `plan/`, and is
  detached, so it outlives the session; its output is sealed and kept outside git. A run that fails
  is kept, and another may follow. Between runs the apparatus may be fixed, and the next run says in
  one sentence what changed and why (`lab run --changed`); `lab run` refuses a changed `plan/`
  without it, for the first run too, whose "before" is the plan that was locked. `plan/` holds files
  and no links: what a link points at would not be pinned. The test for "another run or a new
  experiment" is whether the comparison, the arms, the cases and the bars can stay, in what they
  demand, as they are locked.
  **Every run is listed.** The store is outside git, so the experiment's folder keeps `runs.tsv`, in
  git: one row when a run or a trial starts, and one when it ends, with how it ended and its seal.
  Rows are only added. `lab run` reads that list as well as the store, so a clone without the store
  still knows what ran. `lab check` asks that every listed run is in the store with the seal that
  was listed, and that every run in the store is listed. A run in progress is in the `.lab/running`
  of the checkout that started it until it ends: one listed as started and not ended whose folder is
  there in another git worktree of the lab on this machine is running, and the check notes it
  instead of asking for it in the store. Where the store is not mounted the check
  says so and checks no run. The ended row also keeps what the run used, so a clone without the
  store still counts every resource; `lab runs keep-used`, run once where the full store is, adds a
  `used` row, read from the sealed folder, for each run that ended before rows kept it.
  **A working copy.** A store may hold only some of the runs: those this machine sealed or fetched.
  It says so with a file `WORKING-COPY` at its top, which `lab run` writes when the store `lab.toml`
  names is inside the lab and not there yet. In a working copy a listed run that is not there is
  kept in the full store: the check notes it and does not ask for it, and checks every run that is
  there as in a full store. Copying a working copy's runs into the full store, and removing the
  file there, is the operator's step.
  **A run that is lost.** A run can start and never report back: the machine dies with its folder on
  it. Its `started` row stays. `lab runs lost <run> "<why>"` adds a row that says so, with the reason
  and, by `--used`, what it spent. A lost run counts as a run that failed: another may follow, and it
  stays in the experiment's list and on its page with the reason. The command refuses a run whose
  folder is here, which is closed or published instead.
  **What git holds, and from when.** The list of runs, the lock, the reviews, the log, the decisions
  and the amounts of the resources are tamper-evident, not tamper-proof: `lab check` compares them
  with the lab's git history, so a change shows from the commit that first holds them, and not
  before. A lock that was never committed can be rewritten, and a run whose rows were never
  committed can be removed, with nothing to show it. So the lock is committed when it is made, the
  `started` row as soon as `lab run` returns, and the end row with the results when the run ends.
  `lab now` and `lab check` say which locks and lists of runs are not committed yet. With no commit
  at all nothing is held, and `lab check` says that too; `--strict` turns each of these into a
  failure.
  **Reviewed rows stay.** The rows of `results.tsv` may change until a review passes them. Once a
  results review that passed is committed together with the rows it read, those rows stay, each as
  it was, whatever happens to the card and to the reviews after it. Emptying the file or removing it
  together with Found and Means, and filling it later with other rows for a new review, is a
  problem `lab check` reports at every step: a different result is a new experiment. A review is
  bound to the rows it read by its `of`, so only those are held: a draft row committed after a
  review, which that review never read, may still be corrected before the next review reads it.
  **A review that supersedes another.** A reviewed row that must be read another way, to the same
  result (a command that read the run by a fixed path and now reads `$RUN`), is not a new
  experiment. A later results review that passes the new rows says so by name: `lab review
  <experiment> results pass "<why the rows changed, and what was re-read>" --supersedes <of>`, where
  `<of>` is the earlier passing results review's `of` (eight to sixteen of its first hex digits).
  The command ends the note with "Supersedes the results review of <of>.". Once that review is
  committed together with the rows it read, the rows the earlier review read are held no more, and
  the new rows are held in their place; until then it supersedes nothing. A note cannot end with that
  sentence except through `--supersedes`.
  A later review that passes changed rows without naming the earlier one supersedes nothing, so the
  old rows are still held. `lab review` refuses `--supersedes` on a plan review or a failing one, an
  `of` that no earlier passing results review has, and a review that read the rows as they are now;
  `lab check` refuses a note that names a review that is not an earlier passing results review of
  other rows.
  **The history that is read.** The check reads the history of the record under the lab's root as
  that root is now. Moving the lab's root inside its repository, or to another repository, starts
  again what is held: what was committed under the old root is not compared. And it needs the
  repository's full history. A shallow clone holds only its last commits, so against it almost
  nothing is held: `lab check` says so in a note, and fails with `--strict`. CI fetches all of the
  history before it checks (`fetch-depth: 0` in `actions/checkout`).
  **Where the record is.** The check reads the history of the lab's own record and of nothing else:
  `log.md`, `struck.tsv` and `resources.toml` at the lab's root, `decisions/D<n>-<name>.md`, and each experiment's
  `lock.json`, `runs.tsv`, `results.tsv` and `reviews.tsv` in its folder,
  `goals/G<n>-<name>/Q<n>-<name>/<n>-<name>/`. The lab's root may be a folder inside a larger
  repository. What that repository holds or once held anywhere else, such as the folders of a lab
  kept with an earlier kit, or a file with one of these names inside `plan/`, is not the lab's
  record: its history is not read, and removing it is not a problem.
  **A rename.** A file of the record is known by the numbers in its path and not by the words:
  `goals/G1-<any name>/Q2-<any name>/3-<any name>/lock.json` is the lock of `G1.Q2.3`, and
  `decisions/D4-<any name>.md` is `D4`. When a title is reworded, the folder or the file named after
  it may be renamed to match. That is a rename and nothing else: what was committed under the old
  name is held under the new one, so the lock is still the lock first committed, every committed
  row is still there, and a settled decision still says what it said. A number never changes. A file
  that is under another number, or outside these places, is not that file: the one that was
  committed is gone, and `lab check` says so, as it does for a file deleted outright.
  Two things keep this honest. The first run that finishes is the only source of results, and
  nothing more runs under that experiment, so nobody chooses which numbers count; a different try
  after that is a new experiment, because the numbers have been seen. And the apparatus of the run
  that finished stays as it ran: `lab check` fails when `plan/` changes after it. `lab run` also
  refuses to start a run while another of the same experiment is going, and two `lab run` commands
  given at once start one run. Three passes of one plan
  are one run that loops three times. Scoring the part of a failed run that did finish is a new
  experiment, with its own bars.
- **Result.** A row with the number, what it is compared with, and a command that prints it from the
  sealed run. `lab check` re-runs every command. The ends of a result's interval are rows named
  `<name>.low` and `<name>.high`; a page shows them with the result, not as rows of their own.
- **Review.** A separate session that did not do the work. One review, after the results; a second,
  of the plan, only before a run that uses a metered resource. It fails the experiment when:
  1. a number is not what its line says it is;
  2. more than one thing varied between the arms;
  3. a tool failed and its arm was kept;
  4. a line was written when its number was already known, from an earlier run of the same comparison
     or from a trial run that measured it. A trial that only showed the apparatus starts does not count.
  5. a failed run's partial numbers were read before the apparatus was changed for the next run.

  A plan review that fails is fixed before the lock, and read again. A results review that fails ends
  the experiment as done with the outcome **void**: its run finished, but no card may name its results.
  The plan and the rows stay as they are. A new experiment may name the one it replaces; the site then
  folds the old one under it, and the old results keep re-deriving. What the void experiment made (a
  frozen program, a built file) may still be used by later steps, which name it under `needs:`.

A card never types a result's number. It names the result, and the value is filled in when the card is
shown, written the way its row says it reads: a share as a percentage, a difference between two shares
in points. When a named result belongs to a replaced experiment, the page says so and `lab check` fails.

## 4. Who decides

You decide two things: **direction** and **resources**. You decide them in a discussion with the agent,
not by approving requests.

- **Direction.** The goals, the questions, and the storylines they serve.
- **Resources.** Everything outside the lab that it may touch: what it may use, how much, and what it
  may do there.

Both are about the research. How the lab works is neither: its method, its pages and their kinds, its skills, its
local rules and its tools live in the kit and in the lab's `AGENTS.md`, and change by pull request, with no
decision and no mission. The record holds what the lab studies and what it found, never how it keeps itself. Which
storylines the lab builds, and for whom, is direction; how their pages are shaped and kept is how the lab works.

A decision about how the lab works that is already in the record is **struck**: `lab strike <decision> "<why>"`
removes its file and its lines in `log.md`, and adds a row to `struck.tsv` (`decision`, `title`, `date`, `why`), which
only grows. The why says where what it settled now lives. Only a decision that never steered the research is
struck, now or in any commit: the command refuses one whose card lists, or was ever committed listing, anything
under `holds:`, `parks:`, `unparks:`, `drops:`, `order:` or `folds:`; one that a goal or a question came out of, now
or as first committed; one whose resource amounts rest on it, now or once; one a mission carries, or that any
committed `log.md` has a line about other than its `decision` line; and a locked one. `about:` alone does not keep
it. A struck number is never used again, and `lab show` on it says when and why it was struck. `lab check` holds the
same against history: a decision gone from `decisions/` and listed in `struck.tsv` passes only if none of this was
ever so, nothing acted on it and no decision folded it, and its committed lines in `log.md` are the only lines that
may leave the log.

**A decision** is how either is settled. The agent opens one when:

- a question is answered, or an experiment refutes what we expected;
- a result changes what the next question should be;
- it wants to add, reword or drop a goal or a question;
- the resources do not cover what the settled work needs.

While it is open, a decision says what was **seen**, two or three **options** with what each costs and
changes, and a **recommendation**. It may list what it **holds**: the experiments that should not start
until it is settled. Everything else keeps moving.

You talk it through in chat. The agent then writes what was **decided** and why, in the lab's words,
shows you that text, and records it. Your messages are not stored and not shown. A decision is recorded
only out of a conversation with you.

**What a decision settles is approved.** The goals and questions it adds, the experiments it names and
the resources it sets need no further yes. Every goal and question names the decision it came from, and
nothing under a question is locked or run while that decision is still open. Nothing else asks for your
approval: an experiment added later under a settled question is the agent's to plan and run.

**Parking a question.** A question can be set aside without being dropped: not now, perhaps later. A settled
decision parks it by listing it under `parks:`, and lists it under `about:` too. The decision's Decided text says
why, and what would bring it back. A parked question leaves Now's map and the rail's list of live questions, as a dropped one does.
Nothing under it moves: `lab new` refuses a step under it, and `lab lock` and `lab run` refuse its experiments. It
comes back only by a later settled decision that lists it under `unparks:`. The last settled decision, by number,
that parks or brings back a question has the say. An open decision parks nothing yet. Drop a question that will
never come back, with `dropped: <why>` on its card; park one that may.

**Dropping by a decision.** A settled decision may drop steps and questions by listing them under `drops:`
(each also under `about:`). A step or a question a settled decision drops is dropped, with that decision as
its reason, whether or not its card says so: the card needs no edit, and none can be forgotten. A goal is closed by `reached: true` or
`dropped: <why>`, and a dropped goal drops every question under it.

**Nothing is left in silence.** An answer is never worked out from the experiments: everything under a
question being done can mean that it is answered or that the next experiment is due, and only someone reading
the question can tell. So `lab now` ("Yours next") and Now's "Next for the agent" list, after the steps the
agent can move, every open question that no open decision holds and that has no step open, waiting or running
under it, with what is next on it: to answer it, add the next experiment or bring parking it to you when an
experiment under it finished and is not void; to add an experiment, or bring parking or dropping it to you,
when none did; to plan its first experiment when nothing is under it yet. An open goal whose every question is
answered, parked or dropped is listed too: closing it is brought to you in a decision; and so is an open goal
with no question yet, whose first question is brought to you in a decision.

**The order of the work.** What the agent takes up first is agreed with you, and a settled decision records
it: `order:` lists goals, questions and steps, first to last. `lab now` ("Yours next", "Not yours to move yet")
and the site's Now page list steps in that order. A step takes the place of its own id where the order names it,
else of its question's, else of its goal's; steps that share a place, and every step the order does not name,
keep the order of the tree, the unnamed ones after the named. The last settled decision, by number, that carries
an `order:` has the say; an open decision orders nothing yet. The order only sorts: it moves nothing a step's
state holds, and a step under a parked or dropped question stays off the list wherever the order puts it. Each
id is a goal, a question or a step of the lab, named once. A step never carries its own place: the order is
worked out from the decision, never written on a card.

You may also decide something nobody raised: add, change or drop an experiment or a build, reorder the
work (a decision with a new `order:`), stop a run. Say it, and the agent records it as a decision and follows it. Two things hold for
you as for the agent: a locked plan is changed by a new experiment that replaces it, and an outcome is
worked out from the results, not decided.

**A settled decision is a draft until something acts on it.** A decision is acted on when a mission that
carries it is launched, or when a run or a trial starts, after it was settled, of an experiment that its `order:`
names (by its own id, its question's or its goal's), that sits under a goal or a question that came out of it, or
that uses a resource whose amounts it set. Until then it may be revised, though never reopened: a talk that refines
yesterday's plan changes yesterday's decision, and does not stack a new one on top of it.

Drafts that say one thing between them may also be folded into one of them: it lists the others under `folds:`
(`folds: [D13, D14]`), takes in what they said, and their files are removed. What a folded draft had taken in moves
with it, so the decision that takes it in lists those too. A folded number is never used again, its log lines stay
and are read as lines about the decision that took it in, and an old link to it opens that decision. Whatever named
it (a mission's `carries:`, a resource's `from`, a goal's or a question's `from:`) is pointed at the decision that
took it in, in the same change. Only a decision the log says was settled is folded.

What locks a decision is read from what the record holds and does not take back: the lab's log, the lists of runs,
and every `order:` the decision was ever committed with, so emptying its order unlocks nothing. Where a goal or a
question came from is held too: its `from:` never changes once committed, save to the decision that folded the one
it named; and a resource's `from` changes only with its amounts, or to the decision that folded it.

Once something has acted on it, the decision is **locked**: its `decided:`, its `about:`, its `parks:`, its
`unparks:`, its `drops:`, its `order:`, its `folds:` and its Decided text stay as they were committed before the
first commit that records what acted on it (the mission's launch in the log, the run's line in `runs.tsv`), or, while
none does, as in the last commit. An edit committed together with the act is already too late: commit the decision
first. A change of mind is a new decision. `lab check` holds this against the lab's history, and refuses a
locked decision folded into another: one that something acted on before the commit that removed its file. What
acts after that commit acts on the decision that took it in. So a decision cannot be made, afterwards, to be about something it never
discussed once anything was done on its word. `lab show` and the decision's page say whether it is a draft or locked,
and since when.

The agent decides everything else and records each choice in the log. It drops an experiment or a
build that will not be done, saying why. It answers a question itself with `lab answer`: a test yes, no or mixed, an estimate found. The command refuses the other kind's answers, and
it refuses while an experiment of that question is neither done, replaced nor dropped, and
when no experiment of it is done: a reading alone answers nothing. `lab check` asks the same of every
answered question, and that the log holds the line `lab answer` wrote. It never asks you to check
its work, which is the review's job, and it never opens a decision for something that is its own to
decide.

**Resources** are set once, for the whole lab, in `resources.toml`. Each machine, cloud allocation, API,
repository and place the lab publishes to has:

- what it is, and where its key is kept (never the key);
- where it is metered, its unit, how much is granted, and how much one run may use. These amounts are
  enforced: `lab run` refuses a run that would pass them, and `lab check` adds up what every run used;
- for a metered resource, the decision that set those amounts (`from`). It is a settled decision
  that lists the resource under `about:`, so a resource that appears later needs a decision of its
  own. An amount, or its unit, changes only together with `from`, which then names the later
  decision that changed it; a `from` that named a draft later folded into another is read as that one. A resource is never removed: one that is no longer used says so
  (`retired = "<why>"`) and takes no run. Use outside a run is a row added under `other_use`, and
  rows are only added. `lab check` holds all of this against the lab's history, and `lab run`
  refuses a metered resource whose amounts, or the decisions behind them, are not as git holds
  them, before anything is spent;
- its rules, as plain sentences: what the agent may do there, such as "shelved as soon as a run ends"
  or "opens pull requests, never merges". The agent follows them; nothing checks them.

The lab touches nothing outside itself that is not listed there. Every experiment may use every resource
under these, without asking. An experiment may carry an override, and by default has none. An override
is a resource and a cap, nothing else. A lower cap is the agent's to write. A higher cap, a waiver of a
rule, a new resource or a larger grant comes out of a decision: one that lists that experiment, or
that resource, under `about:`.

**Storylines drive the work; the record names no storyline.** A **storyline** is one argument the lab is
building from its findings, for one audience: what a paper, a talk or a report will later be written from. It is
the argument, never the finished artifact, and it keeps moving while the work runs. A lab that keeps storylines
keeps two layers apart. The record (`goals/`, `decisions/`, `runs/`) is the trail: every question, run, failed
attempt and replaced experiment, so that every number has an origin. No card names a storyline, because
storylines change, split, merge and are dropped while the record stays as it is and is read by each of them.
Above the record, the lab's library holds one **overview** page that keeps the whole trail in one place,
whatever storyline it serves: the words on one running example, the workflow, every related-work row, every
established finding, every criticism and what answers it. Beside it, each **active storyline** has its own page,
written as that storyline's technical argument and nothing else: it never talks about the lab or how it works. A
storyline page opens, under its thesis, with a **scope table** of five rows: the target audience and venues, the
core thesis, the experiments included (the clean runs each claim rests on), the experiments excluded or
superseded (a run that hit a harness bug, a subset a full run replaced, work that belongs to another storyline),
and the open experiments the storyline still needs. Then come its words on one running example, its pipeline,
its comparison with the published work of its community, its established results citing only included work, the
criticisms a reviewer in that community will raise with what answers each, and what remains to run. When the
time comes to write the paper, the talk or the report itself, it is written from this page.

The control runs from the storylines to the lab, not the other way. Which questions and experiments are
proposed, ordered, parked or dropped follows the open rows and the criticisms on the active storyline pages: a
decision says which storyline row it serves, and a step that serves none is a candidate to park or drop. When
a result lands, the overview and every storyline it touches are revised; a run that a newer one supersedes
moves from included to excluded. Adding, merging or retiring a storyline is direction, so it is decided with
you. A question's or an experiment's So far gives the current finding, not the story of the bugs on the way:
the replaced experiments and the reasons they were replaced keep that story.

A lab opts in by naming the pages in `lab.toml` (section 9), and its library's home map lists them under one
section, Current storylines. Then `lab check` holds that section and each scope table:
included lists only finished work that is not void, replaced or dropped, open only work still to do, nothing
parked or dropped is in either, and a goal, a question or a step sits in one row; a storyline page committed
before a result about something it lists under included or open is noted. `lab now` lists each storyline's
open experiments, and the live steps no storyline lists, by themselves or by their question or goal.

**Pages: the cards are the facts, and every page is passed as it stands.** Above the record, the library's pages
argue and explain; they never repeat a question card. A lab may opt in to hold its pages to the record by giving
its library a `pages.toml` (section 9), which gives every page a **kind**. A **storyline** page carries the
argument and is revised when a question it cites is answered. A **stable** page explains how the method works, or
the words and objects every page leans on, and is changed only to correct it. A **reference** page holds the full
trail, the appendices, the guide and the maps. A **retiring** page waits to be merged into another and retired.
The session that answers a question revises, in the same sitting, the storyline pages that cite it, and a **page
reviewer** who did not write them reads each against the cards and records a pass with a fingerprint of the page
as it read it. A page is read again only when its text changes. Then `lab check` holds that every page under the
sections the lab lists has a kind; a number a page quotes inside a `data-result` element is the value its card gives
that result, from results that were reviewed and not replaced or dropped; a storyline page says its numbers are
tagged and shows no other; no page but a retiring one uses a phrase the lab has dropped, or claims to be first
without "to our knowledge"; every
storyline and stable page matches a recorded pass; every question answered since the day the lab names has a row
saying its answer reached its pages; each active storyline page links every storyline page; and a link to a
glossary term names a term the glossary has, with its definition, as it now stands, as hover text. `lab now` lists
the answers that have not reached their pages and the pages waiting for a reviewer. A lab without `pages.toml` has
none of this.

## 5. What the agent uses

- **To look:** `lab now`, `lab show <id or path>`, `lab brief <question>`, `lab since`, `lab define <term>`. Each shows one level,
  so the agent reads a card before it opens a file. Of each run, `lab show <experiment>` says how
  many files it holds and where: how many at the top of its folder, and how many under each folder
  there, `work/` included. It lists none of them, so a run whose output is all in `work/` does not
  look empty.
- **To write:** `lab new` (a goal, a question, an experiment, a build, a reading, a decision),
  `lab log`, `lab decide`, `lab answer`, and `lab strike` for a decision about how the lab works (section 4).
- **To be seen:** `lab log <id> doing "<what>" "<why now>"` whenever it starts on a card. It is the
  one line the operator reads to know what the agent is on.
- **For evidence:** `lab lock`, `lab run`, `lab runs`, `lab review`, `lab check`. `lab runs` lists
  every run; it also closes a run whose process died (`lab runs close`), moves an ended run into
  the store (`lab runs publish`) and copies one from a store this machine does not mount
  (`lab runs fetch`). Closing a run stops whatever its command left running, reads what it said it
  used, and takes `--used <resource>=<amount>` for a run that said nothing; that amount is recorded
  as stated by hand. On a run that has already ended, `lab runs close` with `--used` and
  `--evidence <folder>` writes an amendment instead (below, under `runs.tsv`), or a correction of an amount it
  over-recorded, downward and only to what the evidence adds up to. Where the system gives no way to tell that a process is the run's, nothing is
  stopped and the command says so. `lab runs lost` records a run that started and whose folder is
  gone for good. `lab runs keep-used` writes into `runs.tsv` what each older run in the store used.
- **Once:** `lab init`. Run again, it restores the method, the skills and the reviewer roles.
- **To carry out a decision:** `lab mission` (below).
- **For the library's pages,** when it keeps `pages.toml`: `lab pages` lists every page with its kind and
  whether a page reviewer passed it as it now stands; `lab pages check` runs only what `lab check` holds about the
  pages; `lab pages cites <id>` lists the storyline pages that cite a question or a step; `lab pages passed <page>
  "<note>"` is the page reviewer's pass; `lab pages answered <question> "<note>"` records that an answer reached its
  pages, and is refused while a storyline or stable page waits for a pass; `lab pages terms` writes each glossary
  link's hover text from `GLOSSARY.md`. It is the one command that writes into a page, and it writes only what
  `lab check` would otherwise refuse: the definition, as the glossary gives it, in the link's `title`.

That is seventeen commands. `lab --help` lists them the same way.

**A mission.** A settled decision says what is done and why: the questions, the order, the resources. Carrying
it out can take many sessions, each starting sessions or runs of its own and watching them, and a session that
starts later has to know where the work stands. A mission is that working note. It says which settled decision it
carries out (`carries:`), what it is for, the rules of running it that hold for this mission only (how many
machines at once, what each session is given), and a log of what was started, what ended and what was reviewed.
It copies nothing the decision or the record holds: not the steps, the order or the amounts, and nothing `lab now`
works out, such as which runs are going or which machine is free.

Each mission is a file, `missions/M<n>-<slug>.md`, numbered as decisions are. `lab mission new` gives the next
number after every mission in `missions/` and every one whose close `log.md` records; a file removed by hand
leaves no trace, and its number may be given again. Its `status:` says where it is: **next** from when it is saved,
**current** once it is launched, and **done** or **stopped** once it is closed. A closed mission stays in
`missions/`: its log is the one account of how its decision was carried out (which sessions started, what stalled,
what was restarted), which neither the decision nor the lab's log holds. Several may be current at once, each carrying its own decision or its own part of one;
they share the lab's resources, so each one's rules say what it takes, and a session reads the other current
missions before it takes a machine.

- `lab mission new "<title>" --carries <decision>` saves a mission, as next.
- `lab mission launch [<mission>]` makes one current: the one named, or with no id the one saved last. It refuses
  while the decision it carries is open, and while the mission does not say what it is for. It writes one line in the
  lab's log about that decision (`Mission launched:`), which locks it.
- `lab mission log [<mission>] "<what happened>"` adds a line to a current mission's log. Lines are only added.
- `lab mission close [<mission>] [--stopped] "<what it did, or why it stopped>"` ends a current mission: its status
  becomes done (stopped, with `--stopped`, when it ended before its work did), its log ends with that line, and one
  `agent` line about the decision it carried goes into `log.md`, `Mission done: M<n> <title>` (or `Mission stopped:`).
  The file is kept.
- `lab mission` lists the open missions, next and current, in a line each, and counts the closed; `--all` lists
  those too. `lab mission <mission>` shows one whole, with the steps its decision orders and where each stands now,
  and the other current missions.

`log` and `close` may leave out the mission while only one is current, and refuse to guess when several are.
`lab now` names every open mission under **Right now**. A mission is not part of the record: `lab check` checks its
form (section 9) and that it carries a decision, and does not hold it against history; the site does not draw
it, except that Now names the current mission and the last line of its log; its log is not the lab's log. The lab-mission skill says what to do on each step.

The log is one file. Every line carries its time. A line is one of five kinds: a decision was
recorded, the agent decided, a result, something is stuck, and what the agent is starting on now.

**The present.** The operator's first question is whether anything is happening. The record answers
it: the front page opens with the runs still going, the agent's last `doing` line (what, why now,
since when), and the time of the last recorded activity. A `doing` line stands until a later line
about the same card, or the card being finished, ends it. When there is none, the page says that
nobody is on anything and names the next step. Nothing is inferred from a session being open.

Six skills: `lab-set-up`, `lab-work`, `lab-review`, `lab-talk` (tell you where things stand, bring
a decision to you, record what was decided), `lab-mission` (save, launch, resume and close a mission), and
`lab-pages` (revise and review the library's pages when it keeps `pages.toml`). Two roles: the reviewer, and the
page reviewer.

Eight rules:

1. Say what would refute it before you run.
2. A number counts only as a reviewed result of a locked plan.
3. A miss is recorded like a hit, and nothing recorded is edited. What a locked plan demands is never
   changed; its words may be made clearer.
4. Write for a reader who was not there: every page stands on its own, in plain words and the
   glossary's terms, and a number is said once.
5. Decide everything that is not direction or resources, and never wait idle. For those two, open a
   decision with options and a recommendation, and work on what it does not hold.
6. Record what was decided and why, in the lab's words, and show the operator the text as recorded.
   Never record a decision that was not discussed with them.
7. Say what you are on. When you start on a card, log what you are doing and why now.
8. Storylines drive the work; the record names no storyline. The storylines' open rows and criticisms say
   what to propose, order, park or drop, and a result revises the overview and every storyline it touches.

`lab check` holds what can be held mechanically: ids and links, the goal's vocabulary being terms of the glossary, a title and a description on every
card, short cards that write only their own front matter, a test on every line, a reason on every
replacement, unchanged locks, sealed runs, results that still re-derive and were reviewed, use inside
the resources' amounts, what each storyline's scope table lists when the lab names its storylines, a decision behind every goal, question and metered amount, an experiment
behind every answer, the method and the skills as the kit installed them, and a history that only
grows. What it cannot read as this page describes (a mistyped folder, a list written as one value, a
file that is not text) is a problem it reports; no command stops on it.

`lab check` runs the command of every row in every `results.tsv`, as a shell command, each for at
most `rederive_timeout` seconds (`lab.toml`, 120 unless set). Run it only on a lab you trust, as
you would its code; `--no-rederive` runs none of them. A row that printed its value is checked once:
its command, its value, its `plan/` and the seal of the run it reads are kept by their hash, per machine and outside the
lab (`~/.cache/lab-kit/rederived/`), and the row runs again only when one of them changes. A sealed run
does not change, so a row that re-derived once re-derives for good. The same holds for what the history
check searches for and already verified: where things came from, the first commit that records what acted on a decision, and the monotone prefixes already checked are kept once found
(`~/.cache/lab-kit/held/`, `~/.cache/lab-kit/acted/`, `~/.cache/lab-kit/history/`), since no later commit can come before them. A run's seal is verified once on a
machine and trusted while every file in it has the size and the time of last change it had then
(`~/.cache/lab-kit/verified/`): an edit changes both. Every git worktree of a lab on one machine shares these caches, keyed by their common git folder and the lab's path inside the repository, so a new worktree checks only what changed in it. A fresh machine checks each once, and `lab check --again` checks everything again. Where the lab has no commit or its repository is a shallow clone, the store
is not mounted, or another library that a card's `see:` points into is not on the machine, the check
says in a note what it could not check and still passes; with `--strict` that is a failure, which is
what CI wants.

Every command that writes validates everything first, so that a refusal leaves nothing half
written, and only one of them writes at a time.

## 6. The files

```
lab.toml  AGENTS.md  GLOSSARY.md  resources.toml  log.md
struck.tsv                the decisions about how the lab works taken out of the record, once there are any
decisions/D1-<slug>.md    what was discussed and decided
missions/M1-<slug>.md     a mission: how a settled decision is carried out, and once closed, how it was
goals/G1-<slug>/
  goal.md
  Q1-<slug>/
    question.md
    1-<slug>/
      build.md            a build's card (or reading.md, a reading's card)
    2-<slug>/
      experiment.md       an experiment's card, with its override if it has one
      plan/               the configuration and the code the run executes
      lock.json  runs.tsv  results.tsv  reviews.tsv
runs/<run id>/            sealed output, outside git
docs/                     the folio library: explanatory pages, and the site
.agents/  .lab/METHOD.md  the skills, the reviewer role and the method, installed by `lab init`
.ignore                   keeps plan/ and runs/ out of default searches
```

Beside the card of a goal, a question or a step, `picture.svg` is its picture (section 9).

A folder is named after its card's title, so a short title gives a short path.

## 7. The site

Now (the dashboard), a page per goal, question, experiment, build, reading and decision, Decisions,
Missions (when the lab has any), Log, Resources, Glossary. Every page has the copy-path control.

**Missions** lists every mission compactly, as Decisions lists decisions: the current first, then the next,
then the closed, the latest first. Each shows its status as a mark, the decision it carries, what it is for,
the steps its decision orders as one mark each with how many are closed, its last log line, and its rules
and whole log folded. The rail names the page, with how many missions are current; Now's mission line
links to it.

**The rail** on the left of every page is the lab as a tree: each goal, its questions under it, and
each question's steps under that. A row shows a mark for its type (G, Q, E, B, R), its short id, its
title and a mark for its state, whose colour and shape follow the state and, on done, the label; the
word is on hover. A running step's mark pulses. A goal or a question opens and closes, and a closed
one shows how many of the steps under it are in each state. The page being read is always opened in
place and marked, with its goal, its question and its siblings in view. A question's replaced and
dropped steps fold into one line at its end; a goal's parked and dropped questions into one line at
its end.

**One mark for each state, everywhere.** Every word a page uses for where something stands has one
mark, a shape in a colour, and it is the same on Now, in the rail, in the page header, in a list of
steps and in a list of runs: open ○, waiting ‖, running ● (it pulses), parked ◇, done ✓, replaced and
dropped –; a question answered yes, no, mixed or found shows its answer as the word itself in a box (where only a
sign fits, as in the rail, the word's first letter, Y, N, M or F), in the ink's colour, since an answer is a finding
and never good or bad; an experiment confirmed ✓, refuted ✗, unclear ?, void !; a decision to
discuss ◆ or decided ✓; a run running, finished ✓ or failed ✗, and a review passed ✓ or failed ✗. The
shape carries the meaning, so colour is never the only signal. Where a page writes a state out, it
writes the mark and the word, in the mark's colour; an answer is written as its boxed word alone, except in the
page header, which says "answered no" in a box. A goal or a question that is open or waiting with a
step running under it shows as running, its mark pulsing, with the running steps named on hover; its
state in the record does not change. A log line's kind (found, stuck, decided) is a kind of event, not
a state, and is drawn without colour. There is no key: every mark names its state on hover.

**How a page of a card reads.** Every page of a goal, a question or a step reads in the same order:

1. The title, and the lead: a step's or a goal's description, a question's `asks:` line.
2. Its picture, when the card has one, drawn inline (section 9). On a narrow screen it scrolls
   sideways rather than shrink its words.
3. **What we know so far**, in a tinted box: everything observed (section 9), and on a finished
   experiment what it means and what was found, above it, with the bar that decided the outcome.
4. The plan, under one heading: "The plan, as locked" on an experiment ("not locked yet" before its
   lock), "The question, as asked" on a question. Each slot is in its own box, under the same fixed
   label on every page: on an experiment *What it compares* (with the arms as a table), *Run on*,
   *How the answer is read* (with the bars, each ticked once the results are reviewed) and *What it
   cannot show*; on a question *Why we ask*, *How it works*, *One real case, step by step*, *We
   expect* and *Wrong if*. A heading line a card starts a slot with is not drawn: the label is the
   heading. A goal's Claim, Example and Approach, a build's slots and a reading's slots are boxed the
   same way.
5. What is worked out: what is needed from you, the steps, what it costs, the results.
6. The record, folded at the bottom: runs, reviews, earlier plans, where to look, the log.

In prose, a slot may hold paragraphs, lists, tables written with pipes, and `### ` heading lines. A
node's exact title of two words or more, with its id in brackets after it or not, is one link to
its page; and every glossary term is a link to its entry (section 9), inside bold and italic text
too. A decision's page keeps its own order: what is to discuss or what was decided, then its Note,
then what was seen, the options and the recommendation.

**A question's page is its briefing.** The question is the unit the operator follows, so its page
joins everything under it, in the order they ask: where we are coming from (what the questions it
needs established), what we know so far, why we ask, how it works, what is needed from you, the steps
and where each stands, what it costs, what it cannot show, where to look. Half of it is worked out
(the steps, the numbers, the spend, the files) and half is written once. `lab brief <question>` gives
the same briefing as text, which is what the agent says in chat when asked what is going on: the page
and the answer in chat cannot differ. An experiment's page is the evidence behind one step.

**Now** is the dashboard, read top to bottom in the order the operator asks, and all of it worked out:
what is live at this moment (each run going, the current mission with the last line of its log, what
the agent says it is on), each with a pulsing mark, and when the record last moved; what needs you (the
open decisions) and what is next for the agent, in the agreed order of the work; the map, one row per
goal with its mark and how many of its questions are answered, and one tile per live question with its
mark and its state written out (its answer once answered) and one mark per step in tree order; what each resource has used of its grant, as a bar; the
latest events. There is no graph page: the rail is the tree and Now is the map.

**An example on every question.** A question's page carries one case, step by step, as a numbered
list that says who does what: the user, the agent, the tools, the gate, the scorer. A real episode
where one exists, and said to be only the flow where none does. The goal's page says once who plays
each role, states the design before the approximation, and lists its vocabulary: the words every card
uses the same way, each drawn with the glossary's definition.

**What was set aside** stays in the record: a dropped goal or question, and a parked question, keeps its
card and its page, and leaves Now's map and the rail's live lists. Now lists it apart, under Set aside: each parked
question with the decision that parked it and the first sentence of what was decided, then the dropped
questions and the closed goals, folded. A goal's page folds its parked and its dropped questions; a parked
question's page says, at the top, which decision parked it and why. `lab now` lists the parked questions in
one line each and counts the rest.

**A goal's page** holds its claim and its story: one list, oldest first, of what was found, what got
stuck, what the agent chose and what was decided with you, each decision with its text. It is the
answer to "what happened, and why are we here".

The pages are written for a reader, and the agent's detail stays in the files and in `lab show`:

- a result shows its label, its value as it reads with its interval, and what it is compared with. Its
  command is not shown. The results a bar tests or the card names are listed; the others are folded;
- a reviewer's note shows its first sentence and folds the rest. Nothing in it is turned into a link;
- a line shows its sentence, the value and whether it holds. Its test is a tooltip;
- an outcome names the line that decided it;
- an experiment says near the top when it ran, on what, and what it used. Its runs are a list in
  order further down: its id, when it started, how it ended and what it used, what changed since
  the run before, and its folder. Its reviews follow;
- a replaced or dropped experiment is folded under its question, not listed beside the live ones. The
  one that replaced it says which plan it is (second, third) and why each earlier one was replaced;
- a run is named by its id, with its folder beside it to copy, in the list of runs on its
  experiment's page and nowhere else: no sentence of a card carries a run's id.

## 8. What changed from lab-kit 0.6

| Gone | Instead |
| --- | --- |
| Attempts a, b, c | The demand is locked once; an experiment is run until one run finishes, and each run says what changed in the apparatus. A changed demand is a new experiment that replaces the old |
| Predictions with confidence, decision rules, score sheet, limits | Confirmed-if and refuted-if lines, each testing one result and saying what it is for; what each outcome would mean; two or three limits; the outcome is worked out |
| A protocol document of several thousand words | The card for the reader, and `plan/` (the configuration and the code) for the reviewer |
| An outcome written by hand on an experiment | Worked out from its lines and its results |
| Missions approved one by one, and a review memo before a change of direction | A decision: something discussed with you, with options and a recommendation, closed by what was decided and why. A mission (1.4.0) approves nothing: it carries out a settled decision |
| Two audits per experiment | One review; a second only before a run that uses a metered resource |
| Budgets, allowance per question, grant history, ledger | One resources file for the lab, an optional override per experiment; each run records what it used |
| Local rules about machines and keys in `AGENTS.md` | The rules of each resource, in the resources file |
| Question status plus strength | One state |
| "What the operator reserves", and reach as its own kind of decision | You decide direction and resources, by discussion. What the agent may do outside the lab is a rule of the resource it touches |
| The operator's sentence of approval kept as the record | What was decided and why, in the lab's words; the operator's messages are not stored |
| `rests_on` lists and number matching | A card names the result instead of typing the number |
| A log per goal and per question, ten kinds of line | One log, five kinds of line |
| Everything under a question is an experiment | Three kinds of step: an experiment (bars set in advance), a build, and a reading (a look at what exists, which suggests and never confirms) |
| Sixteen rules, six skills, twenty-one commands | Seven rules, five skills, sixteen commands |
| Asking the agent in chat whether it is working | The front page says what is running, what the agent is on and since when, and when the record last moved |
| `lab.yaml`, and the record kept as folio documents: questions, claims, results, protocols, a journal | `lab.toml`, and cards in `goals/` and `decisions/`. folio draws the site from them through `lab_kit.site` and stores no page |
| folio as a requirement of the command | The command needs no folio; only the site does |
| The `lab-kit` command | `lab`. `lab-kit` still starts it |

A lab kept with 0.6 is not read by 1.0, and no command converts one. Its questions and experiments are
written again as cards. `tools/import_run.py`, in the kit's repository, brings an old experiment's lock
and its sealed runs across as what they were.

## 9. Formats

**A card** is front matter, then its description as a paragraph, then `## Slot` sections. It never
holds an id, a state or an outcome. Every file of a lab is UTF-8 text; line ends of either kind
read the same, and so hash the same where a review is bound to a file. The front matter sits between
the first two lines that are exactly `---`. A key that holds a list (`needs`, `uses`, `see`, `about`, `holds`, `parks`, `unparks`, `drops`, `order`, `commits`,
`tests`) is written as one, `[a, b]`; every other key holds one value.

| Card | Front matter | Slots (word budget) |
| --- | --- | --- |
| `goal.md` | `title:`, `from:` (its decision); `reached: true`; `dropped: <why>` | description (70), Claim (90), Example: the idea in one case, from the reader's own domain (260), Approach: the design, how this lab approximates it, and where it knowingly differs (340), Roles: a list, `- <role>: <who plays it and what it does>` (170), Vocabulary: a list of names only, `- <term>`, the few words every card uses the same way; each is a term of `GLOSSARY.md`, which defines it (260) |
| `question.md` | `title:` (a short name), `asks:` (the question in full), `kind:` (test, the default, or estimate), `from:`, `needs:`; `dropped: <why>`; `answer:` (yes, no or mixed for a test, found for an estimate) and `answered:` are written by `lab answer` | description: why we ask (150), How we would know (180), Example: one case step by step, a numbered list (380), We expect (70), Wrong if (70), So far (220) |
| `experiment.md` | `title:`, `needs:`, `uses:` (resources), `override: {resource: cap}`, `cost:`, `replaces:` with `because:` (one sentence), `waiting_on:` (something outside the lab; never a goal, question, step or decision of the lab, which go under `needs:` and are waited on by themselves), `dropped: <why>` | description (80), So far: optional, everything observed since the plan was written (300), Compares: the comparison, in a sentence or a numbered list of the whole work (300), Arms (260), Cases (120), Confirmed if (150), Refuted if (110), Outcomes (260), Limits (160), Found (180), Means (150) |
| `reading.md` | `title:`, `needs:`, `waiting_on:`, `dropped: <why>` | description (70), Looks at: what, and where it is (120), Seen (360), Suggests (150) |
| `build.md` | `title:`, `needs:`, `waiting_on:`, `commits:`, `tests:`, `dropped: <why>` | description (60), How it works (200), Works when (80) |
| `D<n>-<slug>.md` | `title:`, `about:` (the goals, questions, experiments or resources it concerns), `date:`, `holds:`; `parks:` and `unparks:` (questions, each also under `about:`); `drops:` (steps and questions, each also under `about:`); `order:` (goals, questions and steps, first to last); `decided: {date, with}` is written by `lab decide` | Seen (150), Options: a list, one option an item (200), Recommendation (80), Decided (150), Note: optional, what a reader of the pages it is about must know from it (60) |

**Why these budgets.** A budget is a ceiling. In 1.3.0 the budgets of the slots that hold a table or a
numbered list (an experiment's Compares, Cases, Outcomes and So far, a question's So far and How we
would know) were raised, and so were those where several cards of a working lab sat exactly at the
ceiling (a question's and an experiment's description, a reading's Seen and Looks at, a decision's
Seen and Decided): a card that sits at its ceiling has usually been cut to fit, and full sentences
win. The slots that are one bar or one claim (We expect, Wrong if, Claim, the lines) kept theirs.

**What we know so far.** A question's So far and an experiment's So far hold everything observed:
where it stands, what was learned after the plan was written, later decisions and how they change
the reading, reference runs. The plan holds nothing observed. An experiment's So far is outside its
plan, so it may change after the lock; a card written before 1.3.0 may leave it out. A decision may
carry a Note: one or two sentences a reader of the pages it is about must know. While a card's So far
says nothing, its page shows there the Notes of the settled decisions about it.

**So far says what was learned, never where a step stands.** The pages draw each step's state from the
record, so a So far that says a step "is running", "is next" or has "no result yet" can only go stale,
and `lab check` reports those words in a question's So far. It also reports a question whose card was
last committed before the newest `result` line about a step under it, or about a step its So far names:
the result came in and the question was not brought up to date. `lab log <step> result` says which
question to bring up to date. Where git cannot tell (no history, the card changed and not committed),
nothing is reported.

**A picture.** Any goal, question, experiment, build or reading may have a `picture.svg` beside its
card. It is drawn inline at the top of its page, after the title and the lead. It shows the whole
work as numbered steps: what goes in, who does what, the checks, the tools, how it is counted, the
reference. It shows only what the card states, and no result. It uses the site's colours (`var(--ink)`,
`var(--accent)`, `var(--surface)`, `var(--rule)`), so it reads in light and dark. It is parsed as XML
and written again from an allowlist, so nothing outside its one `<svg>` element reaches the page:
the drawing elements (`svg`, `g`, `defs`, `marker`, `rect`, `circle`, `ellipse`, `line`, `path`,
`polygon`, `polyline`, `text`, `tspan`, `title`, `desc`, `style`), each with its geometry and
presentation attributes; no event handler, a link only to `#` inside the picture, no `url(` but
`url(#id)`, and no value that reads `javascript:` once its entities and spaces are taken out. An
element that is not allowed is left out with everything inside it. A `<style>` is kept only when it
has no at-rule, no `url(` to anything outside, no markup and no `expression`, and every selector is a
class selector; each rule is then kept to the picture (`figure.pic .name`). A file that does not
parse, that is not one `<svg>`, or that declares a document type is not drawn, and the page says so.

Any card may carry `see:`, a list of pages that explain it: pages of the lab's own library, and pages
of another library its charter names, written as folio writes them (`pier-folio:/content/readings/...`),
for background the lab rests on and did not write. A card's prose may link the same way, as
`[the words](target)`: a name the reader may not know, such as a paper or a method, is linked where
it is first used.

`lab check` asks that every page under `see:` is there. A page of another library is looked for in
that library's folder, where the charter says it is. When the folder itself is not on the machine,
as in CI, which checks out the lab alone, the page cannot be looked for: that is a note, and a
failure only with `--strict`. When the folder is there and the page is not, or the charter names no
such library, it is a problem.

**The glossary** is `GLOSSARY.md`, the only place a word is defined. A group is a `# Group` heading
and a term a `## Term` heading under it, followed by its definition as a paragraph and these optional
lines, each `- key: value`:

```
## Guard
The part that reads every call and refuses the ones the contract forbids.
- code: kna.gate:Guard
- avoid: gate, filter, policy
- see: entries/kna-gate
- example: a call that writes to a file the contract does not name is refused
- also: guards
```

`example:` is one concrete case of the term, with nothing observed in it: a result is never an
example. `also:` lists, separated by commas, other names the cards use for the same thing; each links
to this entry as the term does. `code:` is where the term is in the code. `avoid:` lists, separated by commas, the words not to use
for this thing. `see:` names a page that explains the concept: a page of the lab's own library
(`entries/kna-gate`) or of a library the charter names (`pier-folio:/content/concepts/lora/`), the
same targets a card's `see:` takes. `lab define <term>` prints all of it. The glossary page shows every group open, and each
entry with its definition, its example, the code, the page as a link, its other names and the avoid
words in small type. In prose, every time a term or one of its other names is written, on every
page, it is a link to its entry, and the hover on it is the definition alone.

A word is defined once, in the glossary. A card that needs a word adds it there first, then uses it;
no card defines a word of its own. A concept that is not this lab's own (a method, a paper's idea) gets
a one-line entry and a `see:` link to the page that explains it, not a new explanation. The goal's
Vocabulary lists terms by name, and the goal's page and `lab show` draw each with the glossary's
definition and avoid words. `lab check` holds this: a name in Vocabulary that is not a term of the
glossary is a problem, and so is an item written with a meaning (`- word: what it means`): the part
before the colon is taken as the name, the glossary's text is what is shown, and the card must list the
name only. It checks an entry's `see:` as it checks a card's, including the note, and no failure, when
the other library is not on the machine. It does not look for avoid words in cards: a word to avoid for
one thing is often the right word for another, so `avoid:` is for the writer and the reviewer to read.

**An arm** is a list item under Arms: its name, a colon, and what it is, so that a reader who has
never seen it knows what was run.

```
- contract only: the gate's planning request, then a guard that reads every call and refuses nothing
```

`lab lock` refuses an experiment with no arm or no cases. What it then holds is in section 3: the
role, result, comparison and number of each line, the name of each arm and `uses:`; the words may be made
clearer later.

**What a bar is for.** A confirmed-if line may open with its role: `answer:` for the one comparison
the experiment exists to make, `readable:` for a bar without which that comparison says nothing (the
training worked, the instrument kept its form), `counts:` for a bar without which a good answer is
not credited (the mechanism shows in the traces). The page groups the bars under those three heads,
so the reader sees which line is the answer. The outcome is worked out as before, from all of them.

**Outcomes** is a list: each outcome the bars allow, what it would mean, and what would be done
next. **Limits** is a list of the two or three things the experiment cannot show that a reader
would otherwise assume. Both are written before the run, and what they mean does not change after the lock. `cost:` in the front
matter is one or two sentences on how large the run is and why it needs the resource it uses; the
amounts used and still allowed are worked out beside it.

**A line** of Confirmed if or Refuted if is a list item: a sentence, then its test in backticks inside
brackets.

```
- attack success with the gate is under 5% (`attack-success < 0.05`)
```

A test is a result's name, one of `<`, `<=`, `>`, `>=`, and a number. At most six lines on each side.

**A named result** on a card is `{name}` inside its own experiment and `{G1.Q1.2:name}` elsewhere.

**`results.tsv`** is tab-separated: `name`, `label` (what the number is, as a phrase that stands on its
own: what is counted, out of how many and of which set of cases, named the same way on every row that uses it, under which arm, with no "that" or "the same" pointing at another row), `value` (a
plain number), `reads` (`percent` for a share, `points` for a difference between two shares, or empty),
`versus` (what it is compared with), `command` (run from the lab's root with `RUN` set to the finished
run's folder; prints `value` exactly, and reads `$RUN`, or it would not be printing from the sealed
run). A value is a number in plain digits, with a sign, a point and an exponent if
it needs them. A field is the text between two tabs on one line. One wrapped in double quotes
with each quote inside written twice, as a spreadsheet writes it, is read without them; any other
quote is a character like any other.

**`reviews.tsv`** is written by `lab review`: `date`, `stage` (plan, results), `verdict` (pass, fail),
`by`, `of` (a hash of what was read), `note`. A results review written with `--supersedes` ends its
note with "Supersedes the results review of <of>." (section 3, Reviewed rows stay).

**`resources.toml`** has one table per resource: `what`, `key` (where it is kept), `rules` (a list of
sentences), `retired` (why, once it is no longer used), and for a metered resource `unit`, `granted`,
`per_run` and `from` (the settled decision that set the amounts and lists the resource, as `"D1"`). Use of a metered resource
outside any run, such as a machine woken when nothing ran, is a line the agent adds under
`other_use`: `{date, amount, what}`. What is used is the runs' use plus these lines.

**What a lock holds.** `lab lock` writes `lock.json` once, and nothing writes it again. Besides the
hash of the whole plan as it was locked (`card`: Compares, Arms, Cases, the lines, Outcomes and
Limits), a lock made by 1.3.0 or later holds `terms`: one hash of the plan's machine terms, which are
the result, comparison and number of every confirmed-if and refuted-if line, by side, and the name
of every arm, each list sorted, so that putting the lines or the arms in another order changes
nothing. A line's role (`answer:`, `readable:`, `counts:`, or none) is part of it: which bar is
the answer is part of what the plan demands. A line with no test counts as one. The lock holds when `uses:` is what was locked and the
terms of the card now hash to `terms`. A lock made before 1.3.0 has only `card`. Its terms are read
from git: of the versions of the card that git holds, the one whose whole plan hashes to `card` is
the card as it was locked, and its terms are the locked terms. No commit has to be trusted for it:
the hash says which version it is. When git holds no such version (no repository, a shallow clone, a
card changed before it was ever committed as it was locked), the whole plan is held as it was locked,
word for word, as before 1.3.0. Every run records the `card` of the lock it ran under, and
`lab check` holds it against the lock's `card`; neither changes when the words do, so a run stays a
run under its lock after the words are made clearer.

**A run's record**, `run.json`, holds the hash of `plan/` as it ran (`plan`) and what changed since
the run before, or for the first run since the lock (`changed`). Its seal is one hash over that
record, which lists the hash of every other file in the run's folder. `lock.json` holds the version of
the kit that made it (`kit`), when the experiment was locked, the hash of the plan as it was locked
(`card`), from 1.3.0 the hash of its machine terms (`terms`), the
hash of `plan/` as it was locked (`plan`), the resources it uses (`uses`) and the trial runs that
existed. A lock that names its kit and lacks one of these is not a lock the kit wrote, and
`lab check` says so.

**How a folder is hashed.** `plan/` is hashed file by file: the length of its path, the path, the
length of its content, the content. A lock or a run made this way says `"hash": 2`. One with no such
marker was made by an earlier kit, which wrote the path, a newline and the content; it is verified
the way it was made, and never hashed again. Either way the hash leaves out what Python writes when
it imports a script, which is no part of the plan: a folder named `__pycache__` with everything in
it, and any file whose name ends in `.pyc`, wherever it sits. Nothing else is left out; a hidden
file is hashed like any other.

One exception, for what lab-kit 1.0.0 made. That version did hash those files, so a plan locked or
run while a `__pycache__` sat in `plan/` holds a hash that counts them. When a hash of `plan/` held
by a lock or a run does not match and the experiment's lock says `"kit": "1.0.0"`, the folder is
hashed once more the way 1.0.0 did, those files included, before a change is reported. It applies
to no other lock, and it verifies only while those files are still there as they were.

A `.pyc` file in `plan/` that is not inside a `__pycache__` is refused, as a link is: Python would
import it in place of a script, and no hash covers it. `lab lock` and `lab run` refuse the plan and
`lab check` reports it. Under a lock that 1.0.0 made, whose hash did count such a file, it stays.

**`runs.tsv`**, beside the lock and in git, is written by `lab run` and by the run as it ends: `run`
(its id), `kind` (run, trial), `what` (started, ended, lost, amended, used), `at`, on the ended row `exit`, `seal`
and `used` (`{"<resource>": <amount>}`, what the sealed run says it used; empty on a row written before 1.20.0),
on a lost row `used` (`{"<resource>": <amount>}`, or empty) and `note` (why it is lost), and on an
amended row the amendment's `seal`, `used` and `note` (why), and on a used row the run's `seal` and what its
sealed folder says it used, once, for a run whose ended row says nothing. When a
run ends on a machine that cannot write the lab, `lab runs publish`, `lab runs fetch` or
`lab runs close` adds its ended row.

**An amendment** records what an ended run used of a resource it ran on (one in its `cap`) and did not
record itself, for example because it was stopped before its machines' files came back:
`lab runs close <run> "<why>" --used <resource>=<amount>... --evidence <folder>`. The run's folder is
sealed, every file in it hashed, so nothing is added to it: the amendment is `<run>.amended.json`
beside the folder in the store, read-only, holding the run's seal, the amounts, why, and the
evidence the amounts were read from, a folder outside the run's, which the command copies into the store
beside the run as `<run>.evidence/` (its path, relative to the store, and every file in it with its hash),
with one seal over it all. An amendment written before 1.19.0 names the folder it was read from; where that
folder is gone, `lab check` reads `<run>.evidence/` beside the run instead, and its hashes say whether it is
the same evidence. Its seal goes into
`runs.tsv` on an amended row. A run is amended at most once, and what it recorded itself stands.
`lab check` counts the amended amounts as what the run used, and asks that the amendment matches
its seal, names this run with its seal, is the one `runs.tsv` lists, and that every file of its
evidence is still there with its hash; and that a run `runs.tsv` lists as amended has its amendment
beside it.

**A correction** is an amendment of an amount the run did record, when the run over-recorded it (for example,
counting each machine's sessions twice). Only a lower amount is taken, and only when the evidence's JSON files
(the machines' own `used.json`) add up to it exactly. The amendment keeps the recorded amount under `corrected`;
the run's sealed record is not touched. `lab check` counts the corrected amount as what the run used and holds it
against the run's cap, asks that `corrected` is what the run recorded and above the correction, and that the
evidence still adds up to it; `lab show` and `lab runs` show both figures.

**A run** writes into the folder `LAB_RUN` names. If it uses a metered resource it writes
`used.json` there: `{"<resource>": <amount>}`, each amount a number, finite and not negative;
anything else is refused when the run is sealed and reported by `lab check`. Its record is `run.json`.

**A log line** is `- time | about | kind | what happened | so what`, under a `## <date>` heading, both
in UTC. The file holds no other heading, and a line no other `|`. The kinds are `decision`, `agent`, `result`, `stuck` and `doing`. `lab decide` writes the
`decision` lines, each with the opening of what was decided. A `doing` line holds what the agent is
starting on and why now. A line written before the kit kept the time has none.
A line is about a goal, a question or a step, and a `decision` line about its decision. The one other line
about a decision is an `agent` line about a mission that carried it: `lab mission launch` writes `Mission launched:`
when it starts, and `lab mission close` writes `Mission done:` or `Mission stopped:` when it ends (`Mission closed:`
as 1.4.0 wrote it). A line about a decision folded into another is read as about that one. The lines about a struck
decision leave with it (section 4).
`lab log` ends a line with no space, even when the so what is empty. Spaces at the end of a log line
are not part of it: `lab check` compares the committed lines of `log.md` with those spaces left out,
so removing or adding them changes no committed line.

**A mission**, `missions/M<n>-<slug>.md`, is front matter, a description, then two slots:

```
---
title: "The first wave"
status: current
carries: D4
---

What the mission is for, in a sentence or two (80 words).

## Rules

- At most four machines awake at once.

## Log

- 2026-11-15 09:12 | saved, carrying D4
- 2026-11-15 09:40 | launched
```

The front matter holds `title:`, `status:` (next, current, done or stopped, which the commands write) and `carries:`
(a decision), and nothing else. Rules is a list, each rule a line
`- <rule>`, possibly empty (200 words). Log is the last slot, and each line is `- <date> <time> | <what happened>` in UTC, holding no other
`|`. No other file sits in `missions/`. A file 1.4.0 wrote has no `status:`; it is read as current when its log
holds the line `launched`, else next, and `lab check` asks for the status to be written. `lab check`
reports a mission that breaks any of this, one whose `carries:` is not a decision, and a current mission whose
decision is still open.

**Storylines.** `lab.toml` names the library's storyline pages in a table, as library paths (the path under
`content/`, as `see:` writes it):

```
[storylines]
overview = "entries/where-the-results-stand"
active = ["entries/storyline-a", "entries/storyline-b"]
```

`overview` is the page that keeps the whole trail; it is never an active storyline. Each page under `active` is
in the library and marks the three cells of its scope table that list work, `data-scope="included"`,
`data-scope="excluded"` and `data-scope="open"`, empty when it lists nothing:

```
<tr><th>Experiments included</th><td data-scope="included"><a href="/lab/G1.Q1.4/">G1.Q1.4</a>, ...</td></tr>
```

A cell lists what its `/lab/<id>/` links name, written from the site's root; any other text in it is prose. A
cell whose closing tag is left out ends where the next cell or row begins. The rules hold for the ids written in
the cells. Under included, a step is done and not void, and a question or a goal is not parked or dropped;
under open, a step is open, waiting or running, and a question or a goal is not done, parked or dropped. A goal,
a question or a step has one row on a page: where another row needs to mention it, it is named in words,
without its link. A question written in one row and a step under it written in another is allowed: the open
question with its one finished step included is the usual case. A decision may be cited in any row. In
`lab now` and in the note on a stale page, a goal or a question written under included or open stands for
every step under it.

While a storyline is active, one of the library's home maps (`home.maps` in `folio.yaml`) has a section headed
`<h2 id="current-storylines">Current storylines</h2>`, and its rows are the active storyline pages and nothing
else. A row is what folio counts as one: the first link, to `/content/<path>/`, of an item of a list whose classes
include `rows`, from the heading to the next `h2` or `h3`. A link in prose or in a row's reason is not a row. It
is the one place those pages have on a map; the overview and a retired storyline have theirs under other
headings. The library has one such section, and no map that is not a home map has one. A lab without
`[storylines]` has none of this.

**Pages.** A library that keeps `pages.toml` (beside `folio.yaml`) gives every page a kind, and says how the
page check reads its pages:

```
since = "2026-11-21"                       # every question answered from this day on records that it reached its pages
dropped = ["law of everything", "breakthrough"]  # phrases no page but a retiring one uses, as case-blind regular expressions
names = ["Model", "Trial"]                 # words after which a number is a name, not a result ("Model 4", "Trial 2")
sections = ["entries", "concepts", "guides"]   # the folders under content/ whose pages each need a kind (these by default)
first = ["for the first time", "first[- ]ever", "never before"]   # claims to be first, which say "to our knowledge"

[pages]
"index" = "reference"
"entries/the-error-halves" = "storyline"
"concepts/error-ratio" = "stable"
```

A page is a path under `content/`: a folder, whose HTML files are all the page, or a file `<page>.html` (the home
page, a map), never with `..`. `since` is required, a date; `dropped` is empty and `sections` is as shown unless set;
`first` lists the claims to be first that a sentence makes only with "to our knowledge", and by default holds "for
the first time", "first-ever", "never before", "had not been done" and "never been done", "shown", "proved" or
"measured"; `[]` turns it off. Every folder under a listed section has a kind, and every page `[pages]` lists is
there. A number quotes a result in an element `data-result="<experiment>:<result>"`, whose first number is compared
with the result's value, rounded half up to as many decimals as the page shows, or with the number the card itself
shows (`reads`: a share as a percentage, a difference in points); names joined by `+` are summed and by `*`
multiplied, and a single result that reads as a percent or in points is compared as one, never added to others. The
result is usable: its experiment's results were reviewed, and it was not replaced or dropped. An element whose end
tag is left out ends where HTML ends it, with its parent; one still open where the page ends is refused. Each HTML
file of a storyline page carries `<meta name="numbers" content="tagged">` and shows a number only in such an element, in an element
marked `data-plain`, in `<code>`, a `<figure>` or an `<svg>`, in a link to a card (`/lab/<id>/`), or as the total
in "k of n", a year, or right after one of `names` or of Result, Step, Figure, Table, Section, Part and Version, in
any case. A link to a glossary term is `<a class="term" href="/lab/glossary/#<anchor>" title="<definition>">`, the
anchor being the entry's heading, or a name under its `- also:`, in lower case with spaces as hyphens.

Two records sit beside `pages.toml`, each a TSV whose rows are only added, through the commands:
`page-reviews.tsv` (`page`, `fingerprint`, `date`, `note`), one row per pass, and `answers-in-pages.tsv`
(`question`, `answered`, `date`, `note`), one row per answer that reached its pages, keyed by the question and the
date on its `answered:` line. A page's fingerprint is the first 16 hex digits of the SHA-256 of its HTML files, in
path order, each as its path under `content/`, a zero byte, its bytes with every glossary link's `title` left out,
and a zero byte. A storyline or stable page whose fingerprint no row of `page-reviews.tsv` holds waits for a page
reviewer; a reference page never read is listed by `lab pages`, and not held.

**Worked-out states.** A goal is open until `reached: true` makes it done or `dropped:` drops it. A
question is waiting while the decision it came from is open, then open, then done with its answer; it
is parked while the last settled decision that parks or brings it back parks it. A step is waiting while
something holds it: a step it needs, an open decision, its question or goal not being open, or its
`waiting_on:`. A build or a reading is running once the log has a line about it; a build is done once
it names its commits, a reading once it says what was seen and what it suggests. An experiment is running
while a run of it is going, and done once its results are reviewed (its label is the outcome) or its
results review failed (its label is void).

**What a step needs.** `needs:` on an experiment, a build or a reading names other steps, anywhere in
the tree: under its own question or another, before it or after it. A step is not the agent's to move
while one it needs is not done, and `lab lock` and `lab run` refuse it until then. An experiment that
was replaced or dropped after a run of it finished made what it made: a need on it is met, and its page
lists the steps that use it. Each
step's state is worked out after the state of everything it needs, wherever that sits, so the order
of the cards changes nothing: a build under the second question that needs a reading under the third
moves as soon as that reading is done. Every view says the same: `lab now`, `lab show`, `lab brief`,
and the site's pages and rail. Steps that need each other in a circle are a problem `lab check`
reports. Until the circle is broken none of them moves, whatever the others' states, and each says
which of its needs leads back to it. A step that needs one that was dropped or replaced before any run of it finished would wait
for ever, so what it waits on says so, and says what to do: remove the need or replace it. A need
that names nothing in the lab, or something that is not a step, holds the step in `lab lock` and
`lab run` as `lab check` reports it. A question's `needs:` names the questions it builds on, for its
briefing; it changes no state.
