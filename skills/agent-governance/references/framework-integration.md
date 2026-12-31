# Framework integration

Apply `govern()` from [policy-patterns.md](policy-patterns.md) at the tool boundary, and call `start_request()` once per agent run. The framework decorator goes outside `@govern`, so the framework registers the governed function.

| Framework | Integration |
|-----------|-------------|
| **PydanticAI** | `@agent.tool` above `@govern(policy, audit)` |
| **OpenAI Agents SDK** | `@function_tool` above `@govern(policy, audit)` |
| **CrewAI** | Wrap `tool.func` for every tool of each `crew.agents` entry before `crew.kickoff()` |
| **LangChain** | Wrap the callable before building the tool |
| **AutoGen** | Wrap the function before registering it with the assistant |

```python
@agent.tool
@govern(policy, audit)
async def search_docs(ctx, query: str) -> str:
    """Search the knowledge base."""
    return await kb.search(query)
```

`govern()` wraps async tools. For a synchronous one, write the wrapper without `async` and `await`; do not hand a coroutine to a framework that expects a plain result.

`functools.wraps` keeps the tool's name. When wrapping in a loop, check that `func.__name__` is the name in the policy, because lambdas and shared helpers are not.
