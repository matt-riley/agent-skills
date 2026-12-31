# Red flags and rationalisations

Go back to tracing if you have not reproduced the failure, read the full error, checked recent changes, or found a working case to compare.

| Rationalisation | Reality |
| --- | --- |
| "It's simple, skip the process" | Simple bugs have root causes too, and the process is quick for them |
| "It's an emergency" | Guessing costs rework and can add new bugs |
| "I can see the problem" | A symptom can have several causes; fixing it leaves the cause |
| "Try this first, then investigate" | An unexplained change muddies the evidence and the handoff |
| "One more attempt" after three failures | The design or an assumption is probably wrong. Stop and escalate |

When escalating, include the repro, each hypothesis tested with its result, what is ruled out, and the access or expertise needed.
