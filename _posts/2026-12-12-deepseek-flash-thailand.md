---
layout: post
title: "DeepSeek Flash: direct vs OpenRouter vs Claude"
meta: "Thailand"
---

Speed is an important factor for me when using AI agents. Some runs are hours long, or overnight. To check I'm working as time-efficiently as possible, I delved into the provider reports on OpenRouter. Currently using DeepSeek directly, among other providers, I was encouraged to see some providers report more tokens per second than the already-fast DeepSeek.

Measuring myself, I was less enthused. By buying from DeepSeek directly, I'm also supporting their further development. I'll continue with DeepSeek for the time being. I'm not sure how OpenRouter runs their tests, but for me in Asia, DeepSeek direct is the clear winner.

I tested five routes for omp on two small tasks: direct DeepSeek, OpenRouter's Relace and Doubleword endpoints, and Claude Sonnet and Opus. Five runs each, from Thailand.

**Direct DeepSeek was fastest on both tasks. I'm keeping it.**

| Route | Arithmetic | File write |
|---|---:|---:|
| DeepSeek direct | **0.79s / 571ms** | **2.17s / 1.92s** |
| OpenRouter / Doubleword | 1.14s / 926ms | 2.46s / 2.20s |
| OpenRouter / Relace | 1.57s / 1.36s | 3.36s / 3.12s |
| Claude Sonnet 5.5 | 1.26s / 1.03s | 5.03s / 4.77s |
| Claude Opus 5.5 | 1.42s / 1.19s | 3.62s / 3.38s |

Cells are wall / model time, median of five runs. Wall includes omp startup and tool execution; model time is omp's per-turn `message.duration`.

## OpenRouter's claim

OpenRouter's provider table for the same model reported these generation speeds on 12 December 2026. I checked again while writing this; the live table had already moved.

| Provider | Claim | Recheck |
|---|---:|---:|
| Doubleword | 331 t/s | 195 t/s |
| Relace | 201 t/s | 201 t/s |
| DeepSeek direct | 161 t/s | 144 t/s |

OpenRouter also claims 603 t/s for Baseten Fast, which I did not test. Every figure in this table is OpenRouter's, not mine; the measured table above is the only one I ran. OpenRouter's latency figure for DeepSeek also moved, from 1.04s to 1.17s.

These are generation speeds, not time to finish a turn. DeepSeek won my runs because it started sooner: 550ms to first token on arithmetic, against 925ms for Doubleword and 1,345ms for Relace. A higher generation rate after a slower start does not make a short turn faster. I treat OpenRouter's table as a hint, not ground truth.

![OpenRouter provider table showing DeepSeek at 144 tokens per second and Doubleword at 195 tokens per second](/assets/openrouter-deepseek-providers.png)

*OpenRouter's provider rows for DeepSeek, Doubleword, and Nebius, 12 December 2026. Columns: input, output, cache read, latency, throughput. [Full size.](/assets/openrouter-deepseek-providers.png)*

Speed compounds. A long omp session is hundreds of turns; an extra second per turn becomes minutes of waiting. Cost per token is not the only number that matters.

## Method

- Arithmetic: `17*23`, one model call, no tools. File write: one `write` call, then `DONE` (two model calls).
- Same omp flags everywhere, with `--thinking off`.
- OpenRouter pinned with `provider.only` and `allow_fallbacks: false`; omp's `upstreamProvider` confirmed every run.
- Claude ran through omp's Anthropic OAuth on a Max plan. All 50 runs returned the right answer.

## Notes

Doubleword was the best OpenRouter route and close on the file task. Relace had the slowest first token. Claude was slower than direct on both tasks; Opus beat Sonnet on the file task, Sonnet beat Opus on arithmetic.

## Caveats

Five runs per route, one machine, one Thai network, one afternoon. The local model is `deepseek/deepseek-v4-flash`; the OpenRouter lanes use `deepseek/deepseek-v4.1-flash-1017`. Same family, not a proven identical snapshot. Cost is left out because Claude's figures would be list-price estimates, not Max-plan bills.

OpenRouter's own route timings are not ground truth. They are measured on its side and may be aggregated or reported differently; some may be misreported. These numbers are end-to-end from Thailand, including the last mile, omp's prompt, and cache state. Being in Asia explains some of the gap, not all of it: prompt size, cache hits, time of day, and provider load move the numbers too.
