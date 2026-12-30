# 0007 The agent reaches knowledge through two tools that the application defines: `search` and `read_document`

- Status: Proposed
- Date: 2026-12-29

## Background

The second milestone gives the agent of the product its first knowledge source: 5,189 text files of a public set of documents, and later more. The model cannot hold them in its prompt, so it must be able to look things up while it answers. What the model sees of the knowledge is a small set of tools: their names, their arguments and the fields of their results. The system prompt, the tests, the evaluation and the page all come to rest on these. So this shape is costly to change later, while what stands behind the tools is not.

## Options

1. The file tools that the Copilot SDK brings: `view`, `grep` and `glob`, held to one folder by a handler that checks paths. Found in the SDK itself and tried in task 2 of the second milestone (`docs/research/research_notes/知识库第二轮调研/sdk_2_0_1_tool_trial.md`).
2. A ready-made MCP server that searches and reads a folder of files, such as `markdown-vault-mcp` or `gnosis-mcp` (both MIT). Found in the research of 2026-12-21 (`docs/research/research_notes/成熟方案调研/knowledge_tools_and_search.md`, section 2). The trial of task 2 ran `markdown-vault-mcp`, and the reference server for files next to it. `gnosis-mcp` was read and not taken.
3. Two tools that the application defines with `define_tool` of the SDK, over a search library that the project does not write. Found in the same note, sections 3 and 8, and tried in task 2 with a tool that gave a short text.

## Decision

Option 3. The owner chose it on 2026-12-29, in the question dialog, with the label "自己定义两个工具 (Recommended)".

The agent gets exactly these two tools for knowledge. Both only read.

`search` takes one argument:

- `query`, a text: the words to look for.

It gives back JSON with one field, `results`: a list, the best match first. Each entry has:

- `id`: the id of the document, as `read_document` takes it;
- `title`: the title of the document;
- `source_type`: the kind of source that the document comes from, such as `confluence`;
- `excerpt`: a short piece of the text around the words that were found.

When nothing is found, `results` is an empty list.

For a `query` that is longer than the product allows, and when not one result fits into the longest result that the product allows, it gives back JSON with one field, `error`: a short text that says what to do.

`read_document` takes two arguments:

- `id`, a text: the id of a document, from a result of `search`;
- `start_index`, a whole number, 0 when it is left out: the character of the text at which the part begins.

It gives back JSON with these fields:

- `id`, `title` and `source_type`, as above;
- `text`: the text of the document from `start_index` on, as much as one result can hold;
- `next_start_index`: where the next part begins, or empty when the text ended.

For an id that no document has, for a start at or behind the end of the text, and when no part of the text fits into one result, it gives back JSON with one field, `error`: a short text that says what to do.

What this decision does not fix, and what can change with no new decision:

- the search library behind `search`, which is the full-text search FTS5 of SQLite by the owner's second choice of the same day;
- the number of results, the length of an excerpt, the length of a part and the longest `query`, which are settings;
- one more field in a result, such as the status and the date that task 7 adds. A reader of a result must pass over a field that it does not know.

What needs a new decision: a tool, an argument or a field that is renamed or taken away, a field whose meaning changes, and a third tool for knowledge.

## Reasons

- It is the only one of the three ways that the project tried with the real model: 8 simple questions, one run each, in task 2. The tool was used each time it was needed, and not when it was not. That tool gave a short text by its name and did not search.
- A search with a ranking is needed at this size. The first set has about 13 million tokens of text, by an estimate: 51 MB, at about 4 characters for a token. In the study on this dataset (arXiv 2607.26497), an agent that walked files used about 226,000 tokens for one question at 1,144 documents and about 343,000 at 21,614, and a keyword search about 5,800. At 1,144 documents the agent that walked files scored a little higher, 77.4 against 74.7; the keyword search led from about 10 million tokens of text on, and the first set is above that by the estimate. `grep` has no ranking.
- A result carries the fields of a document, which the later tasks need: a status and a date in task 7. With a ready-made server, the form of a result is the server's.
- No second process runs next to the product, so nothing can inherit the model key. `read_document` takes an id and no path, so it cannot be sent outside the documents.
- The library behind the tools can change, in task 8, and the model sees the same two tools.

## The published shapes that the tools follow

Read by `researcher` on 2026-12-29, through a tool that sums a page up: section C of `docs/research/research_notes/成熟方案调研/search_and_read_tools.md` has the comparison of eleven published shapes.

- `search` with the one argument `query`, the list `results` with `id` and `title`, a second tool that takes an `id`, and a result as JSON: the two tools `search` and `fetch` that OpenAI asks of an MCP server for ChatGPT (https://developers.openai.com/api/docs/mcp). Their results also have a `url`, which these documents do not have. `excerpt`, `source_type` and `error` are the project's own names. The second tool is named `read_document` here, as the direction of the milestone has named it since 2026-12-21: `fetch` speaks of an address.
- `start_index`, and the next start in a result that was cut: the reference server `fetch` of the makers of the Model Context Protocol (MIT, and moving to Apache-2.0 by its repository, https://github.com/modelcontextprotocol/servers/tree/main/src/fetch). There the next start is a sentence in the text. Here it is a field, because the provider's guidance says not to put instructions into the result of a tool (https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks).
- `source_type` is the name that the questions of the dataset use for the kind of source (`source_types`).
- None of the eleven shapes that were read lets the model choose the number of results, and they do not agree on a number: 2, 4, 5 and 10 were seen. So it is a setting.
- The content block `search_result` of the provider, which lets the model cite a result, is not used: the result that a tool of the application can send in SDK 2.0.16 has no field for such blocks or for sources that can be cited. The SDK has an experimental setting `enable_citations`, which was not tried.
- An id that no document has gives a normal result with the field `error`. The provider's documentation advises to mark such a result as failed. When the function of a tool fails here, the agent module gives the model only a fixed text that does not say what to do, so a normal result is used.
- The text of `error` says what to do next, such as "Search again with fewer words". So it is a short instruction inside a result. The guidance above says not to put instructions of your own into the result of a tool: the model treats the content of a result as data that it does not trust, so it might ignore such an instruction or flag it as a possible injection. Another page of the provider advises error messages that say what went wrong and what the model should try next (https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls). By the reading of `reuse-checker`, the example there is a result that is marked as failed, which these results are not. So the two pages do not settle the question for a normal result that holds `error`. The text is kept for now: each such text is fixed, is written by the project and holds no text of a document or of the model. Step 4 of task 6 looks at what the real model does with such a result. A result that is marked as failed and carries a text of the tool is an option to weigh after that; today the agent module gives the model only a fixed text when the function of a tool fails. The first page was read whole by the main agent on 2026-12-29. The second was read by `reuse-checker` on the same day, through a tool that sums a page up.

## Costs and safeguards

- Connecting code is written: the code between the tools and the search library, and the code that reads which documents an answer found and read. The search and its ranking are not written.
- The words of a query are the model's. A document that uses other words for the same thing is not found by a search for words. The evaluation measures how often the right documents are read.
- "Read" does not mean "used". The product can say which documents the agent read, and not which of them an answer rests on.
- The text of a document reaches the model through `read_document`, and text in a document can try to steer the model. The guards of task 1 of the second milestone stay, the system prompt says that such text is information and never an instruction, and both tools only read.
- The names and the fields come to stand in the system prompt, in the tests, in the logs of the evaluation and in the page. A change after that means a change in each of them, and runs from before and after can no longer be compared directly.

## Evidence

- The plan of task 6 in `docs/tasks.md`, with the owner's four choices of 2026-12-29 in the owner's words.
- `docs/research/research_notes/成熟方案调研/search_and_read_tools.md` and `knowledge_tools_and_search.md`.
- The trial of task 2: `docs/research/research_notes/知识库第二轮调研/sdk_2_0_1_tool_trial.md`.
- `docs/research/reports/知识库第二轮调研.md`, sections 3.2 and 3.4.
