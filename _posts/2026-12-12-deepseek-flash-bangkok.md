---
layout: post
title: "DeepSeek Flash from Bangkok: direct, OpenRouter, and Claude"
meta: "Bangkok, Thailand"
---

I've been using omp with DeepSeek V4.1 Flash. OpenRouter serves a V4.1 Flash snapshot through a long list of upstream providers, including Relace and Doubleword, and I also have Claude models on a Max plan. I wanted to know what the routing actually costs in latency from Bangkok.

The short version: direct DeepSeek was fastest in both tasks. Doubleword was the best OpenRouter route. Relace was the slowest. Claude was mixed: Sonnet beat Opus on arithmetic, Opus beat Sonnet on the tool task, and both trailed DeepSeek on wall time.

All runs were from Bangkok, Thailand (UTC+7), on the same machine, in one afternoon.

## What I ran

Two tasks, five runs per route per task, interleaved so a slow patch on one provider did not land only on one lane:

- **Arithmetic:** one model call, no tools. Prompt: `Reply with only the number: 17*23`.
- **File write:** one `write` tool call to create `hello.txt`, then `DONE`. Two model calls.

The flags were the same everywhere: `--no-session --no-context-files --no-rules --no-skills --no-extensions --no-lsp --mode json --thinking off`, with `--no-tools` for arithmetic and `--auto-approve` for the write task. I used `--thinking off` to isolate the provider path. My local role defaults to `:max`, so normal local use will be slower than these figures.

All 50 runs produced the right answer: `391`, `hello.txt` with exactly `hello`, and `DONE`. For the OpenRouter lanes I checked omp's `upstreamProvider` field on every run; all twenty hit the intended provider.

## Results

| Task | Route | Wall p50 (range) | Model p50 | TTFT p50 | Est. cost |
|---|---|---|---|---|---|
| `17*23` | DeepSeek direct | **0.79s** (0.70-1.05) | **571ms** | **550ms** | $0.000046 |
| `17*23` | OpenRouter / Relace | 1.57s (1.37-2.17) | 1,355ms | 1,345ms | $0.000041 |
| `17*23` | OpenRouter / Doubleword | 1.14s (0.98-1.97) | 926ms | 925ms | $0.000027 |
| `17*23` | Claude Sonnet 5.5 | 1.26s (1.21-2.02) | 1,029ms | 1,023ms | $0.000497* |
| `17*23` | Claude Opus 5.5 | 1.42s (1.01-1.76) | 1,186ms | 1,186ms | $0.000993* |
| File write | DeepSeek direct | **2.17s** (1.76-4.73) | **1,921ms** | **1,092ms** | $0.000166 |
| File write | OpenRouter / Relace | 3.36s (2.91-4.69) | 3,116ms | 1,520ms | $0.000091 |
| File write | OpenRouter / Doubleword | 2.46s (2.34-3.21) | 2,199ms | 1,198ms | $0.000104 |
| File write | Claude Sonnet 5.5 | 5.03s (4.54-6.98) | 4,768ms | 1,975ms | $0.006200* |
| File write | Claude Opus 5.5 | 3.62s (3.24-4.20) | 3,385ms | 1,785ms | $0.011385* |

\* Claude costs are omp's API list-price estimates. I run Claude on a Max subscription, so they are not bills.

"Model" is the sum of omp's per-turn `message.duration`; it excludes omp startup and tool execution. "Wall" includes both. The write task is two model calls on every route, so the model figure is the cost of the whole exchange, not one request.

## What stood out

- DeepSeek direct was consistently quickest. On arithmetic it was 1.6x faster than Doubleword and 2.4x faster than Relace on model time.
- Doubleword was the best OpenRouter route. On the tool task it was close to direct: 2.20s versus 1.92s of model time.
- Relace's weakness was first-token latency: 1.35s on arithmetic, versus 0.55s direct and 0.93s Doubleword. That is the difference you feel in an interactive session.
- Claude's prompt is bigger in omp: about 4.6k tokens for arithmetic and 28.9k for the write task, against 3.1k and 20.3k for DeepSeek. Some of that is provider-specific system prompt and cache writes, so TTFT is not a pure provider-speed comparison.
- On arithmetic, Sonnet was slightly faster than Opus. On the tool task, Opus was faster: 3.38s versus 4.77s of model time. With five runs, I would not read much into the Sonnet/Opus ordering.
- Among the DeepSeek routes, direct was not the cheapest. The OpenRouter lanes cost less on these short prompts. Claude's list-price estimates are much higher because of cache writes, but the Max plan covers them.

## Pinning OpenRouter

OpenRouter picks an upstream provider by its own logic. To compare Relace and Doubleword I pinned each one with `provider.only` and `allow_fallbacks: false`, through omp's `compat.extraBody`:

```yaml
providers:
  openrouter-doubleword:
    baseUrl: https://openrouter.ai/api/v1
    api: openai-completions
    apiKey: OPENROUTER_API_KEY
    models:
      - id: deepseek/deepseek-v4.1-flash-1017
        compat:
          extraBody:
            provider:
              only: ["Doubleword"]
              allow_fallbacks: false
```

The Relace entry was identical apart from the provider name. omp reports the chosen upstream in its JSON stream as `upstreamProvider`, which is how I confirmed the pins held. I used a temporary `~/.omp/agent/models.yml` and removed it afterwards; the direct DeepSeek role stayed as it was.

## Caveats

- Five runs per route, one machine, one Bangkok network, one afternoon. This is a latency snapshot, not a throughput benchmark.
- The local lane is `deepseek/deepseek-v4-flash` through DeepSeek's API. The OpenRouter lanes use `deepseek/deepseek-v4.1-flash-1017`, the slug both Relace and Doubleword serve. They are the same family, but not a proven identical snapshot.
- OpenRouter adds a hop, and upstream load changes. Relace also has multiple endpoint tags; I pinned the provider, not a specific tag.
- Claude ran through omp's Anthropic OAuth path on a Max plan. The model names are the ones omp exposed; no native Claude model IDs were forced.

## Verdict

For interactive omp work from Bangkok, I am keeping direct DeepSeek. It was fastest on both tasks and the difference is large enough to notice on arithmetic. If I wanted an OpenRouter route, Doubleword is the one I would pick. Relace's first-token latency ruled it out for me here. Claude Opus is the better Claude route on the tool task, but it is not faster than direct DeepSeek.

The harness is a small bash script and the raw JSON is still on disk. If the method is useful, I can publish it.
