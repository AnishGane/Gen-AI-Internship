# GenAI Internship - Progress Log

This repository tracks my daily work throughout the internship: exercises, notes, and mini-projects, organized by week and day.

## Repository Structure

```
.
└── Week1/
    ├── day1/
    │   ├── 01_lists.py
    │   └── 02_dict.py
    ├── day2/
    │   └── 03_loops.py
    ├── day3/
    │   └── ...
    └── day4/
        └── ...
```

## Getting Started

This project uses `[uv](https://docs.astral.sh/uv/)` for environment and dependency management.

```bash
git clone https://github.com/AnishGane/Gen-AI-Internship.git
cd <repo-name>
uv sync
```

Run any exercise file with:

```bash
uv run Week1/day1/01_lists.py
```

## Notes

- Each day's folder contains standalone Python files covering that day's learning topics.
- Files are named with a running number prefix (`01_`, `02_`, ...) to keep them in learning order across the whole week.
- Update this README as new weeks/days are added.

## Week1

| Day   | Toics Covered                        | Files                                                  | Link                         |
| ----- | ------------------------------------ | ------------------------------------------------------ | ---------------------------- |
| Day 1 | List, Dictionaries                   | `01_lists.py`, `02_dict.py`                            | [Go to Day1](./Week1/day1/)  |
| Day 2 | Loops, Functions                     | `03_loops.py`, `04_functions.py`                       | [Go to Day2](./Week1/day2/)  |
| Day 3 | Sets, Tuples, Collections module     | `05_sets.py`, `06_tuples.py`, `07_collections.py`      | [Go to Day3](./Week1/day3/)  |
| Day 4 | File Handling, API calls, JSON, OOPs | `08_file_handling.py`, `09_api_calls.py`, `10_OOPs.py` | [Go to Day 4](./Week1/day4/) |

## Week2

| Day   | Toics Covered                                                                       | Files                                                                                  | Link                        |
| ----- | ----------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | --------------------------- |
| Day 1 | First API call to LLM, Temperature experiment                                       | `01_first_api_call.py`, `02_temperature_experiment.py`                                 | [Go to Day1](./Week2/day1/) |
| Day 2 | System vs User prompt, prompt wording sensitivity, top_p                            | `03_system_vs_user_prompt.py`, `04_prompt_wording_sensitivity.py`, `05_top_p.py`       | [Go to Day2](./Week2/day2/) |
| Day 3 | token counting, context window limits, streaming response                           | `06_token_counting.py`, `07_context_window_limits.py`, `08_streaming_response.py`      | [Go to Day3](./Week2/day3/) |
| Day 4 | Context trimming, multi-turn conversation and handling rate limits and errors       | `09_context_trimming.py`, `10_multiturn_conversation.py`, `11_rate_limit_and_error.py` | [Go to Day4](./Week2/day4/) |
| Day 5 | Zero-shot vs Few-shot, Chain of Thought and Structured JSON Output                  | `12_zero_shot_vs_few_shot.py`, `13_chain_of_thought.py`, `14_structured_json.py`       | [Go to Day5](./Week2/day5/) |
| Day 6 | Comparing two different models, building mini chatbot and chatbot with json logging | `15_comparing_models.py`, `16_mini_chatbot.py`, `17_chatbot_with_logging.py`           | [Go to Day6](./Week2/day6/) |

## Week 3

| Day   | Toics Covered                                                              | Files                                                                               | Link                        |
| ----- | -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | --------------------------- |
| Day 1 | CLI Chatbot with argument parse                                            | `01_cli_chatbot_w_argparse.py`                                                      | [Go to Day1](./Week3/day1/) |
| Day 2 | Function / Tools calling and Multi-tool selection                          | `02_function_calling.py`, `03_multi_tool_selection.py`                              | [Go to Day2](./Week3/day2/) |
| Day 3 | Structured Logging, Conversation Summarization, token-budget Summarization | `04_structured_log_w_conversation_sum.py`, `05_token_budget_summarization_w_log.py` | [Go to Day3](./Week3/day3/) |
| Day 4 | REPL chatbot with command and argument with session log JSON               | `06_REPL_chatbot_w_cmd.py`, `07_REPL_chatbot_w_arg.py`                              | [Go to Day4](./Week3/day4/) |
| Day 5 | Test LLM Outputs and test suite and judge LLM Output                       | `08_test_llm_output.py`, `09_test_suite_and_judge.py`                               | [Go to Day5](./Week3/day5/) |
| Day 6 | Async API Call , Rate Limited Concurrency and per-task error handling      | `10_async_api_call.py`, `11_rate_limited_concurrency.py`                            | [Go to Day5](./Week3/day6/) |

---

## Week 4

| Day   | Topics Covered                                                            | Files                                                                                     | Link                        |
| ----- | ------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- | --------------------------- |
| Day 1 | Self-consistency, positive/negative examples, reusable prompt templates   | `01_self_consistency.py`, `02_positive_vs_negative_examples.py`, `03_prompt_templates.py` | [Go to Day1](./Week4/day1/) |
| Day 2 | Pydantic schema validation, self-correcting retry loop, entity extraction | `04_pydantic_validation.py`, `05_self_correcting_retry.py`, `06_entity_extraction.py`     | [Go to Day2](./Week4/day2/) |
| Day 3 | Delimiters & prompt injection awareness, prompt version comparison        | `07_delimiters_and_injection.py`, `08_prompt_version_comparison.py`                       | [Go to Day3](./Week4/day3/) |
| Day 4 | Smart CLI text Toolkit                                                    | `09_smart_text_toolkit.py`                                                                | [Go to Day4](./Week4/day4/) |
| Day 5 | CLI-level testing of the mini project via subprocess                      | `10_test_toolkit.py`                                                                      | [Go to Day5](./Week4/day5/) |
| Day 6 | Mini Project 2: Batch Text Processor (async, logging, validation)         | `11_batch_text.py`                                                                        | [Go to Day6](./Week4/day6/) |

---

## Week 5

| Day   | Topics Covered                                                                 | Files                                                                                                       | Link                        |
| ----- | ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- | --------------------------- |
| Day 1 | Single embedding, batch embeddings, dot product and embedding intuition        | `01_first_embedding_call.py`, `02_batch_embeddings.py`, `03_intuition_similar_vs_different.py`              | [Go to Day1](./Week5/day1/) |
| Day 2 | Cosine similarity, vector comparison metrics, ranking by similarity            | `04_cosine_similarity_from_scratch.py`, `05_comparing_similarity_metrics.py`, `06_ranking_by_similarity.py` | [Go to Day2](./Week5/day2/) |
| Day 3 | Keyword vs semantic search, semantic search engine, Top-K retrieval            | `07_keyword_vs_semantic.py`, `08_semantic_search.py`, `09_top_k_retrieval.py`                               | [Go to Day3](./Week5/day3/) |
| Day 4 | Embedding precomputation, storing/loading vectors, searching stored embeddings | `10_precompute_embeddings.py`, `11_store_load_embeddings.py`, `12_search_stored_embeddings.py`              | [Go to Day4](./Week5/day4/) |
| Day 5 | Text chunking, chunk overlap, chunk-based semantic search                      | `13_text_chunking.py`, `14_chunking_with_overlap.py`, `15_chunk_search.py`                                  | [Go to Day5](./Week5/day5/) |
| Day 6 | Complete semantic search pipeline, interactive CLI, final Week 5 deliverable   | `16_semantic_search_pipeline.py`, `17_interactive_search.py`, `18_final_semantic_search.py`                 | [Go to Day6](./Week5/day6/) |

---

## Week 6

| Day   | Topics Covered                                                              | Files                                                                                | Link                        |
| ----- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | --------------------------- |
| Day 1 | Concept of Vector database, Qdrant Setup and Collection Creation            | `01_vector_database_concept.py`, `02_qdrant_setup.py`, `03_create_collection.py`     | [Go to Day1](./Week6/day1/) |
| Day 2 | Document Chunking, Embedding the chunks, Store chunks in qdrant Storage     | `04_document_chunk.py`, `05_embed_chunks.py`, `06_store_chunks_in_qdrant.py`         | [Go to Day2](./Week6/day2/) |
| Day 3 | Concept of Vector Vector Search, Top-K Search and Payload                   | `07_vector_search.py`, `08_metadata_payload.py`, `09_top_k_search.py`                | [Go to Day3](./Week6/day3/) |
| Day 4 | Reusable Search Service, Filtered Search & Metadata Payload Filtered Search | `10_search_service.py`, `11_filtered_search.py`, `12_metadata_filtered_search.py`    | [Go to Day4](./Week6/day4/) |
| Day 5 | Dataset Evaluation, compare search                                          | `13_evaluation_dataset.py`, `14_evaluate_search.py`, `15_compare_search.py`          | [Go to Day5](./Week6/day5/) |
| Day 6 | Final Vector Database App & Vector Search App                               | `16_vector_search_app.py`, `17_interactive_search.py`, `18_final_vector_database.py` | [Go to Day6](./Week6/day6/) |

---

## Week 7 

| Day   | Topics Covered                                                              | Files                                                                                | Link                        |
| ----- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | --------------------------- |
| Day 1 | RAG Project Setup, Configuration, Document Loading & Processing           | `config.py`, `document_loader.py`, `document_processor.py`    | [Go to file](./Week7/core/ingestion) |
| Day 2 | Document Chunking, Embedding Generation & Vector Storage           | `chunking.py`, `embeddings.py`, `vector_store.py`    | - |
| Day 3 | Retrieval Pipeline, Vector Search & RAG Service           | `retrieval/`, `rag_service.py`    | - |
| Day 4 | Context Building, Prompt Preparation & Answer Generation           | `context_builder.py`, `answer_generator.py`   | - |
| Day 5 | Retrieval Evaluation & Answer Quality Evaluation           | `retrieval_evaluator.py`, `answer_evaluator.py`   | [Go to file](./Week7/core/evaluation/) |
| Day 6 | RAG API Development & Application Integration           | `api.py`, `app.py`, `models.py`, `exceptions.py`, `logger.py`   | - |

---

## Week 8

| Day | Topics Covered | Files | Link |
| --- | --- | --- | --- |
| Day 1 | Document handling and preparation | `core/documents.py` | [Go to core](./Week8/core/) |
| Day 2 | Embedding generation and vector storage | `core/embeddings.py`, `core/vector_store.py` | [Go to core](./Week8/core/) |
| Day 3 | Pipeline integration and application setup | `core/pipeline.py`, `app.py`, `config.py`, `models.py` | [Go to Week8](./Week8/) |
| Day 4 | Dependencies and project documentation | `requirements.txt`, `week8_docs.md` | [Go to Week8](./Week8/) |

---

## Week 9

| Day | Topics Covered | Files | Link |
| --- | --- | --- | --- |
| Day 1 | Agent project setup, configuration, client and data models | `agent/config.py`, `agent/client.py`, `agent/models.py` | [Go to agent](./Week9/agent/) |
| Day 2 | Listing available free models and running a basic agent cycle | `scripts/list_free_models.py`, `scripts/step1_basic_cycle.py` | [Go to scripts](./Week9/scripts/) |
| Day 3 | Building the agent loop and managing repeated steps | `agent/loop.py`, `scripts/step2_agent_loop.py` | [Go to scripts](./Week9/scripts/) |
| Day 4 | Defining tools and connecting tools to the agent | `agent/tools.py`, `scripts/step3_tool_or_not.py` | [Go to agent](./Week9/agent/) |
| Day 5 | Deciding when to use a tool and validating tool behavior | `agent/tools.py`, `tests/test_tools.py`, `tests/__init__.py` | [Go to tests](./Week9/tests/) |
| Day 6 | Integrating and reviewing the complete agent workflow | `agent/`, `scripts/`, `tests/`, `week9_docs.md` | [Go to Week9](./Week9/) |

---

## Week 10

| Day | Topics Covered | Files | Link |
| --- | --- | --- | --- |
| Day 1 | LangChain setup, prompts, structured outputs and LCEL chains | `tasks/01_langchain_setup.py`, `tasks/02_prompts_and_structured_outputs.py`, `tasks/03_lcel_chains.py`, `core/llm.py`, `core/prompts.py`, `lc/chains.py` | [Go to tasks](./Week10/tasks/) |
| Day 2 | Custom tools, tool calling agents and LangChain retrieval | `tasks/04_custom_tools.py`, `tasks/05_tool_calling_agent.py`, `tasks/06_langchain_retrieval.py`, `core/tools.py`, `lc/agents.py`, `lc/retrieval.py` | [Go to tasks](./Week10/tasks/) |
| Day 3 | LangGraph basics, nodes, edges and conditional workflows | `tasks/07_langgraph_basics.py`, `tasks/08_nodes_and_edges.py`, `tasks/09_conditional_workflow.py`, `lg/memory.py` | [Go to tasks](./Week10/tasks/) |
| Day 4 | Graph checkpointing, memory, human review and advanced workflows | `tasks/10_checkpointing_and_memory.py`, `tasks/11_human_in_the_loop.py`, `tasks/12_advanced_graph_workflows.py`, `lg/` | [Go to tasks](./Week10/tasks/) |
| Day 5 | Agentic RAG and adaptive retrieval | `tasks/13_agentic_rag.py`, `tasks/14_adaptive_retrieval.py`, `RAG/`, `data/sample_docs/` | [Go to RAG](./Week10/RAG/) |
| Day 6 | RAG API, evaluation, tests and applied projects | `tasks/15_rag_api_and_evaluation.py`, `api/routes.py`, `app.py`, `data/eval_set.json`, `tests/`, `projects/` | [Go to Week10](./Week10/) |

---

## Week 11

| Day | Topics Covered | Files | Link |
| --- | --- | --- | --- |
| Day 1 | Quality lab setup, configuration and evaluation data loading | `quality_lab/config.py`, `quality_lab/data.py`, `data/eval_cases.jsonl` | [Go to quality lab](./Week11/quality_lab/) |
| Day 2 | Running evaluations and scoring model outputs | `quality_lab/runner.py`, `quality_lab/evaluation.py`, `quality_lab/scoring.py`, `eval.py` | [Go to quality lab](./Week11/quality_lab/) |
| Day 3 | LLM-as-judge evaluation and quality criteria | `quality_lab/judge.py`, `quality_lab/evaluation.py` | [Go to quality lab](./Week11/quality_lab/) |
| Day 4 | Security probes and evaluation test coverage | `quality_lab/security.py`, `data/security_probes.jsonl`, `tests/test_eval.py`, `conftest.py` | [Go to tests](./Week11/tests/) |
| Day 5 | CLI workflow, run results and comparison reporting | `quality_lab/cli.py`, `quality_lab/reporting.py`, `results/runs/`, `results/comparison.md` | [Go to results](./Week11/results/) |
| Day 6 | Complete quality lab run, latest reports and project documentation | `quality_lab/`, `results/latest_baseline.json`, `results/latest_changed.json`, `results/report.md`, `week11_docs.md` | [Go to Week11](./Week11/) |

---

## Week 12

| Day | Topics Covered | Files | Link |
| --- | --- | --- | --- |
| Day 1 | Final project setup, configuration and API skeleton (Internship Knowledge Copilot) | `app/main.py`, `app/core/settings.py`, `app/core/errors.py`, `app/core/logging.py`, `pyproject.toml`, `.env.example`, `check_env.py` | [Go to core](./Week12/app/core/) |
| Day 2 | Document ingestion: text extraction, chunking, embeddings and indexing | `app/ingestion/loaders.py`, `app/ingestion/chunking.py`, `app/ingestion/embeddings.py`, `app/ingestion/service.py`, `app/core/db.py` | [Go to ingestion](./Week12/app/ingestion/) |
| Day 3 | Qdrant vector store, semantic retrieval and source citations | `app/retrieval/store.py`, `app/schemas/models.py`, `app/api/routes.py` | [Go to retrieval](./Week12/app/retrieval/) |
| Day 4 | LangGraph workflow (route, retrieve, answer, validate, respond), structured output, validation and one bounded retry | `app/workflow/graph.py`, `app/workflow/routing.py`, `app/workflow/prompts.py`, `app/workflow/answering.py`, `app/workflow/llm.py`, `app/core/chat_service.py` | [Go to workflow](./Week12/app/workflow/) |
| Day 5 | Streamlit UI, session history, feedback, run traces and evaluation report | `app/ui/streamlit_app.py`, `app/evaluation/runner.py`, `evals/dataset.json`, `data/sample_internship_notes.md`, `data/sample_security_note.txt` | [Go to UI](./Week12/app/ui/) |
| Day 6 | Tests, final demo run with sample documents and project documentation | `tests/conftest.py`, `tests/test_chunking.py`, `tests/test_validation.py`, `tests/test_workflow.py`, `tests/test_api.py`, `README.md`, `Acme_Labs_GenAI_Internship_Notes_DEMO.pdf`, `Orbit_Cloud_Onboarding_Handbook_DEMO.md` | [Go to Week12](./Week12/) |

---

## Internship Progress

- **Month 1**
- [x] Week 1
- [x] Week 2
- [x] Week 3
- [x] Week 4
- **Month 2**
- [x] Week 5
- [x] Week 6
- [x] Week 7
- [x] Week 8
- **Month 3**
- [x] Week 9
- [x] Week 10
- [x] Week 11
- [x] Week 12

---

Owner - AnishGane
email- [anishgane10@gmail.com](mailto:anishgane10@gmail.com)
