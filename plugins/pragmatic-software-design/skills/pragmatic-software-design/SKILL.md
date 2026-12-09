---
name: pragmatic-software-design
description: Use when designing or reviewing how code is structured (modules, interfaces, abstractions, dependencies and names), judging whether a design is minimal and complete, or deciding how much to build for future change. Not for small bug fixes, one-line edits or explaining concepts.
---

# Pragmatic Software Design

Ask four questions of every design decision, in priority order: **Is it sufficient? Is it clear? Is it easy to change? Is it necessary?** When they pull in different directions, the earlier question takes priority.

## Values

- **Sufficient:** every requirement is met and can be verified by a test or check, including edge cases. Validation, error handling and security are part of sufficiency, not extras.
- **Clear:** a reader can understand the intent from names and structure without further explanation.
- **Easy to change (ETC):** do not build for speculative needs. Keep each design decision in one module, make dependencies explicit, and prefer decisions that are easy to reverse.
- **Necessary:** every element traces to a requirement. Remove what no requirement depends on, and add a test for what is needed but unverified. Aim for the fewest concepts, not the fewest lines.

## Structure (adapted from CUPID)

- **Deep:** a module offers a simple interface that hides substantial behavior. Many thin wrappers or pass-through layers add complexity instead of removing it.
- **Focused:** each module has one clear responsibility. Split by responsibility, not by size.
- **Composable:** modules interact through explicit inputs and outputs, with no hidden shared state.
- **Predictable:** each element behaves as its name suggests, with no hidden side effects.
- **Idiomatic:** the code follows the conventions of its language and of the existing codebase.
- **Domain-based:** names and structure reflect the problem domain, not the technology.

**Naming:** name each element for what it means, not how it works, and use one term per concept. If an element is hard to name, it probably has more than one responsibility or unclear boundaries; split it or redefine what it covers.

## Warning signs

Look for these signs of a design problem: shallow modules, pass-through methods, the same design decision repeated in several modules, interfaces or options with only one use, abstractions introduced before a pattern has repeated, unhandled failure cases, and calls to an external service or library scattered across the codebase instead of behind one boundary. Apply principles such as SOLID, YAGNI and DRY only to fix a specific warning sign, not by default.

## Workflow

1. **Before building:** list the requirements and clarify any that are ambiguous. For a non-trivial design, outline at least two alternatives and choose the simplest one that meets every requirement.
2. **While building:** work in small, verifiable steps. For a new system, build a thin end-to-end version first, then extend it.
3. **When reviewing:** check the values, the structure and the warning signs, then report in this format:

```
Verdict: <one-sentence summary>
Missing: <unmet requirements or unverified cases>
Unclear: <names or structure that hide intent>
Change risks: <coupling or decisions that are hard to reverse>
Unnecessary: <elements to remove or simplify>
Priority fixes: <up to three, most important first>
```

Cite specific locations, rank findings by impact, and omit empty sections. If the design has no significant problems, say so instead of inventing findings.
