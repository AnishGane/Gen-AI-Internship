# Acme Labs GenAI Internship Notes (synthetic sample document)

This file is synthetic demo data written for testing the Internship Knowledge Copilot.
It does not describe any real internship.

## Prompt engineering (Week 5)

The team compared zero-shot and few-shot prompting on 50 test prompts. Adding two worked
examples to the prompt raised the rate of valid JSON replies from 71% to 94%. The team kept the
system instructions fixed and only changed the examples between experiments. Reasoning traces
are never shown to users; the interface shows short status labels instead.

When the model returns malformed JSON, the service makes exactly one repair call and then falls
back to a safe "insufficient evidence" answer.

## Vector search (Week 6)

Documents are split into chunks of 800 characters with an overlap of 120 characters. A chunk
size of 400 split tables in half, and a chunk size of 1500 diluted the retrieval scores, so 800
was chosen as the middle ground. Embeddings come from the all-MiniLM-L6-v2 model, which produces
vectors with 384 dimensions. Qdrant stores the vectors and uses cosine distance. For the demo the
team runs Qdrant in local mode; a shared Docker instance is used when several people need the
same index.

## Service design (Week 8)

The FastAPI service exposes a documents endpoint for uploads and a chat endpoint for questions.
Calls to the model provider have a timeout of 45 seconds. The workflow retries retrieval at most
once, and only when retrieval is weak or the answer fails validation.

## Team process

The intern meets the mentor, Priya Sharma, for a weekly review every Thursday at 15:00. In the
last review the team measured a retrieval hit rate of 0.83 at k=4 on a set of 12 questions.
Known limitation: scanned PDFs are not supported because no OCR step is included.
