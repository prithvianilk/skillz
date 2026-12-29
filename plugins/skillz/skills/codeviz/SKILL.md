---
name: codeviz
description: Create diagrams from source code or a PR diff to explain codebase architecture, specific flows, service and module boundaries, entity lifecycles, database schemas, and exact SQL or JSON contract changes.
---

# Codeviz

Generate a focused set of PlantUML diagrams grounded in the code. Treat services, modules, databases, queues, external systems, and their contracts as the units of architecture. Omit class and function inventories. Cite the source files for each diagram and identify any gaps in the available evidence.

## Load architecture context

Check for a repository-root `viz.md` first, on the relevant revisions for a diff. If it exists, use it as the starting inventory of components, entities, relationships, and boundaries. Read the code relevant to the requested view or diff to verify behavior and recover exact contracts, following adjacent code only as needed. Skip a repository-wide scan when `viz.md` covers the scope. If it is absent or incomplete, discover the needed architecture from the relevant source.

## Choose the views

For a behavior-changing PR, start with sequence diagrams of the affected flows. Separate independent write and read paths so each can be followed from its own entry point to the persisted result or response. Use component, state, or schema views where they explain changes beyond that sequence.

- **Architecture or whole codebase:** Start with a component diagram of the major boundaries and their dependencies. Add sequence diagrams for key flows and state diagrams or ERDs where they explain the domain. Split dense diagrams by subsystem.
- **Specific flow:** Use a sequence diagram. Trace the entry point through service calls, database operations, events, consumers, and observable branches or failures. Keep participants at the boundary level and label messages with the operation, endpoint, or topic.
- **Entity lifecycle:** Use a PlantUML state diagram for persistent or domain state changes, including lifecycles enforced implicitly by status fields and guards. Show observed initial and terminal states, transition triggers, and relevant guards. Label changes on edges and states.
- **Database schema:** Use an ERD for a requested schema overview or a PR that changes the schema. For a schema diff, show added, removed, and modified tables, columns, types, constraints, indexes, or relationships. Include the exact changed DDL alongside the ERD. For query-only changes, put the SQL in the sequence flow and omit the diff ERD.

When using Codeviz for a database schema change, add or update a version-controlled ERD in the project repository. Show the affected tables, columns, keys, and relationships.

## Visualize a PR or diff

Resolve the actual diff base and head. For a PR use its comparison or merge base and head, and read both revisions of affected files. For local changes use the requested comparison and state what it includes. Trace changed behavior through neighboring producers, consumers, schemas, and migrations even when those files are outside the diff.

Use names from the code and domain for operations, fields, and records. For every value added or used differently, show where it originates and where it is consumed. Trace an identifier from the event, session, configuration, or lookup that supplies it to the record or response that uses it. Show optional inputs, fallbacks, and the outcome when a lookup misses whenever they affect the change.

Use this palette in every diff view, with neutral styling for unchanged context and a visible legend. Use a PlantUML legend table with a separate labeled color swatch for each status. For a current-state view, use ordinary styling without diff colors.

- **Green** (`#16803D` lines, `#DCFCE7` fills) for additions, including individual new sequence messages, queries, and contract fields.
- **Red** (`#B42318` lines, `#FEE4E2` fills) for removals.
- **Amber or brown** (`#925B09` lines, `#FEF0C7` fills) for existing behavior or elements that changed. When showing both versions of a modified element, label them Before and After and use amber for both. Use green and red for independently added or removed parts within it.

Apply the palette to components, relationships, sequence arrows, states, transitions, schema elements, and contract callouts. Let the legend carry diff status. Use arrow text for the operation, changed behavior, or a contract reference. Where an old and new version are both shown, label them Before and After. Split into paired views when a single overlay obscures the flow. Include a state diagram for each affected lifecycle and an ERD for schema changes.

## Show the data diff at each boundary

Embed changed JSON directly in the diagram, in color-coded PlantUML notes attached to the affected message or boundary. Use green for added fields, amber for modified fields with before and after, and red for removed fields. Group snippets by status if a payload contains multiple kinds of change. Never put JSON in the legend or show a JSON note for an unchanged payload. Unchanged flows and components may remain as context. Start from the actual request, event, or response shape and compare fields recursively. Use full JSON paths for nested fields and `[]` for array items. Show:

- Green additions with the new field name, type, and value or shape. For an entirely new object, array, or message, include its complete shape and all nested fields.
- Amber modifications with exact before and after for each affected field's type, value, default, requiredness, or interpretation. Distinguish changes to what a field means from changes to a fixture value.
- Red removals with the old name, type, and value or shape. For a rename, make both names visible and explain the relationship when supported by the code.

Show changed query parameters, path parameters, and headers directly on their message as well. Include the exact wire name, an example wire value, its type, and changed defaults or semantics. Omit unchanged fields from the compact view. If placement matters, use the existing parent path as context. Show new or removed collection entries separately from changes to the item schema. Apply the complete-example rules below to changed serialized contracts. Label excerpts of supporting internal data as excerpts.

## Show complete serialized examples

For each added, modified, or removed serialized contract at a changed boundary, show the full example at that step. This includes API requests and responses, events, persisted documents, and tool inputs and results. Show the full new example for an addition, the full old example for a removal, and full Before and After examples in paired notes for a modification. Label the missing side as absent. Cover each affected variant with the smallest realistic fixture. Keep unchanged fields and nested values in each example. Annotate changed fields or values with the diff palette. When a flow has both a stored document and a tool or API response, show each at its own boundary.

Use the same synthetic inputs on each applicable revision and capture what the actual consumer receives or what the writer persists. Keep private runtime values out of the examples. For HTTP APIs, run a wire-level test using the real client or handler and a local test peer. For stored documents, read back the result of the real write path. For tool or event payloads, use the producer's serializer. Prefer an existing test that captures or asserts the complete example.

Copy the full example from that evidence. Preserve literal text, prefixes, suffixes, whitespace, nesting, and serialized types. For example, if a speech client prepends a fixed sentence, show the entire sentence followed by the synthetic message in the `input` field. Mark unverified payloads and identify the missing evidence. If the payload is large, split the diagram while keeping the full example visible.

## Preserve exact boundary changes

Inventory every added, modified, or removed SQL execution in the comparison, including calls whose SQL text stays the same but whose bindings change. Put the full statement on the sequence message that executes it or in a note attached to that message. Repeat the full SQL at each affected execution, including repeated calls with different bindings. Show complete Before and After statements and bindings for modifications, marking the missing side as absent for additions or removals. Show backend variants as branches. Unchanged queries may remain as neutral flow context.

Use the SQL emitted by the driver when available. Preserve dynamic clauses and show representative statements with synthetic inputs. Show a descriptive `$parameterName` for each positional bind in the diagram and label those names as display aliases. Keep actual named binds where the application already uses them. Show which code value supplies each binding, including any changed order or meaning. For a variable-length list, show one parameter per value in the example and state how the list expands.

## Prioritize architectural decisions

Start with who calls whom and what each boundary promises. Put endpoint and topic identifiers, request and response contracts, validation, units, time semantics, delivery behavior, and persisted effects ahead of internal steps. For a changed boundary, put the field-level diff next to the corresponding message inside the diagram.

Distinguish changes that can be reverted by redeploying code from effects that survive rollback. Look for lost or overwritten data, already-published events, changed persisted meaning, and consumers that start depending on a new contract. Describe the concrete consequence and any compatibility or migration constraint supported by the code. Skip speculative risks.

## Deliver

Before delivering, check every changed query and serialized contract against the comparison and the captured or asserted examples. Verify that each changed value has a visible source, each affected SQL call has its own full statement and bindings, and the diagram distinguishes persisted data from the delivered response.

Create standalone PlantUML diagrams. Keep all relevant labels, boundary changes, and exact SQL inside the diagrams. Use concise annotations and skip separate descriptions, field tables, and companion reports. When the user requests HTML, embed only the diagrams with minimal navigation in one offline file. Validate with a local PlantUML renderer when available.

Use an opaque white canvas and dark text for published images. Start with these settings and explicitly use `#1F2937` for any labels whose element styling overrides the default. Keep the diff colors on strokes and light fills. Use light fills anywhere a label is drawn.

```plantuml
skinparam BackgroundColor #FFFFFF
skinparam DefaultFontColor #1F2937
```

Inspect the rendered artifact at its destination width against light and dark surroundings before publishing. Check that every label has at least 4.5:1 contrast against the surface directly behind it, including arrows, notes, legend cells, and SQL or JSON snippets. Confirm that all statements and examples are visible, identifiers stay intact across line breaks, and diff colors remain distinguishable. Split dense views and re-render if text becomes too small.

### T3 chat output

Render each diagram to an opaque PNG and embed that image in chat using Markdown image syntax with its absolute path. Keep the PlantUML source alongside it. If local rendering is unavailable, share the PlantUML source and report the rendering blocker.

### GitHub PR output

When the calling PR workflow requests GitHub PR output, render the PlantUML locally to standalone SVG files. Use the supplied merge base and head as immutable commit references for all source reads. Keep source references inside the diagrams. Return the SVG paths in display order and both comparison SHAs to the caller. Use the rendered SVGs for GitHub attachments. For inline T3 chat, render PNGs from the same PlantUML sources. Report a blocker if the diagrams cannot be rendered.
