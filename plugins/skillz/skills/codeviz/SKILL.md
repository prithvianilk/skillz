---
name: codeviz
description: Create diagrams from source code or a PR diff to explain codebase architecture, specific flows, service and module boundaries, entity lifecycles, database schemas, and exact SQL or JSON contract changes.
---

# Codeviz

Generate a focused set of PlantUML diagrams grounded in the code. Treat services, modules, databases, queues, external systems, and their contracts as the units of architecture. Omit class and function inventories. Cite the source files for each diagram and identify any gaps in the available evidence.

## Load architecture context

Check for a repository-root `viz.md` first, on the relevant revisions for a diff. If it exists, use it as the starting inventory of components, entities, relationships, and boundaries. Read the code relevant to the requested view or diff to verify behavior and recover exact contracts, following adjacent code only as needed. Skip a repository-wide scan when `viz.md` covers the scope. If it is absent or incomplete, discover the needed architecture from the relevant source.

## Choose the views

- **Architecture or whole codebase:** Start with a component diagram of the major boundaries and their dependencies. Add sequence diagrams for key flows and state diagrams or ERDs where they explain the domain. Split dense diagrams by subsystem.
- **Specific flow:** Use a sequence diagram. Trace the entry point through service calls, database operations, events, consumers, and observable branches or failures. Keep participants at the boundary level and label messages with the operation, endpoint, or topic.
- **Entity lifecycle:** Use a PlantUML state diagram for persistent or domain state changes, including lifecycles enforced implicitly by status fields and guards. Show observed initial and terminal states, transition triggers, and relevant guards. Label changes on edges and states.
- **Database schema:** Use an ERD for a requested schema overview or a PR that changes the schema. For a schema diff, show added, removed, and modified tables, columns, types, constraints, indexes, or relationships. Include the exact changed DDL alongside the ERD. For query-only changes, put the SQL in the sequence flow and omit the diff ERD.

## Visualize a PR or diff

Resolve the actual diff base and head. For a PR use its comparison or merge base and head, and read both revisions of affected files. For local changes use the requested comparison and state what it includes. Trace changed behavior through neighboring producers, consumers, schemas, and migrations even when those files are outside the diff.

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

Show changed query parameters, path parameters, and headers directly on their message as well. Include the exact wire name, an example wire value, its type, and changed defaults or semantics. Omit unchanged fields from the compact view. If placement matters, use the existing parent path as context. Show new or removed collection entries separately from changes to the item schema. For other boundaries, a selected-field JSON excerpt is fine when labeled as a diff excerpt. For API payloads, use the complete examples below.

## Show complete changed API payloads

For each added, modified, or removed API request or response payload, show the full serialized payload in a note at the call. Show the full new payload for an addition, the full old payload for a removal, and full Before and After payloads side by side or in paired notes for a modification. Label the missing side as absent. Include unchanged fields, all nested values, and each affected variant. Annotate exactly which values or fields changed using the diff palette.

Use a wire-level test for each applicable revision. A wire-level test runs the real HTTP client or handler against a local test peer and inspects the body the receiver actually gets. For outbound requests, point the real client at a local mock endpoint and inspect the captured request. For responses, send a test HTTP request to the real handler and inspect the response received by the test client. Run an existing test that checks the full body, or capture it with a local test peer. Use the same synthetic inputs for Before and After.

Copy the full body from that evidence. Preserve literal text, prefixes, suffixes, whitespace, nesting, and wire types. For example, if a speech client prepends a fixed sentence, show the entire sentence followed by the synthetic message in the `input` field. If a full body cannot be verified, mark that payload as unverified and state what evidence is missing. If the payload is large, split the diagram while keeping the full payload visible.

## Preserve exact boundary changes

Put exact changed SQL in notes on the sequence messages that execute it. Show backend variants as branches. For changed statements, include the complete before and after, or mark the missing side for an addition or removal. Preserve full dynamic templates and changed bindings. Label concrete examples with their inputs. When only a binding changes, show its before and after. An unchanged call may remain as neutral flow context.

For non-API boundaries, trace the actual JSON through producers, consumers, serializers, schemas, and fixtures. Use exact source values or reproducible serialized examples for changed fields. Include each affected variant. Label unresolved dynamic values and omit private runtime data.

## Prioritize architectural decisions

Start with who calls whom and what each boundary promises. Put endpoint and topic identifiers, request and response contracts, validation, units, time semantics, delivery behavior, and persisted effects ahead of internal steps. For a changed boundary, put the field-level diff next to the corresponding message inside the diagram.

Distinguish changes that can be reverted by redeploying code from effects that survive rollback. Look for lost or overwritten data, already-published events, changed persisted meaning, and consumers that start depending on a new contract. Describe the concrete consequence and any compatibility or migration constraint supported by the code. Skip speculative risks.

## Deliver

Before delivering in any format, compare each changed API payload shown in the diagram with the body captured or asserted by its wire-level test. If rendering, check that the complete examples and exact changed values are visible in the result.

Create standalone PlantUML diagrams. Keep all relevant labels, boundary changes, and exact SQL inside the diagrams. Use concise annotations and skip separate descriptions, field tables, and companion reports. When the user requests HTML, embed only the diagrams with minimal navigation in one offline file. Validate with a local PlantUML renderer when available.

### T3 chat output

Render each diagram to an opaque PNG and embed that image in chat using Markdown image syntax with its absolute path. Keep the PlantUML source alongside it. A raster image keeps its label and background colors when T3 changes theme.

Set the diagram canvas to white and use dark text. Start with these settings and explicitly use `#1F2937` for any labels whose element styling overrides the default. Keep the diff colors on strokes and light fills. Use light fills anywhere a label is drawn.

```plantuml
skinparam BackgroundColor #FFFFFF
skinparam DefaultFontColor #1F2937
```

Before posting, inspect the rendered PNG on light and dark surroundings. Check that the canvas is opaque and every label has at least 4.5:1 contrast against the surface directly behind it, including arrows, notes, legend cells, and SQL or JSON snippets. Fix styling and re-render if needed. Split diagrams whose labels are too small at chat width. If local rendering is unavailable, share the PlantUML source and report the rendering blocker.

### GitHub PR output

When the calling PR workflow requests GitHub PR output, render the PlantUML locally to standalone SVG files. Use the supplied merge base and head as immutable commit references for all source reads. Keep source references inside the diagrams. Return the SVG paths in display order and both comparison SHAs to the caller. Use the rendered SVGs for GitHub attachments. For inline T3 chat, render PNGs from the same PlantUML sources. Report a blocker if the diagrams cannot be rendered.
