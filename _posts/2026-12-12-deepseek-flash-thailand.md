---
layout: post
title: "DeepSeek Flash: direct vs OpenRouter vs Claude"
meta: "Thailand"
---

Speed is an important factor for me when using AI agents. Some runs are hours long, or overnight. To check I'm working as time-efficiently as possible, I delved into the provider reports on OpenRouter. Currently using DeepSeek directly, among other providers, I was encouraged to see some providers report more tokens per second than the already-fast DeepSeek.

Measuring myself on short tasks, I was less enthused. Then I tested longer outputs, and the picture split: OpenRouter's sustained generation claims mostly held up, but first-token latency decided the short turns.

**Direct DeepSeek wins short turns. Doubleword wins long outputs on consistency. Baseten Fast is fastest when it starts, but it often does not.**

## Short turns

| Route | Arithmetic | File write |
|---|---:|---:|
| DeepSeek direct | **0.79s / 571ms** | **2.17s / 1.92s** |
| OpenRouter / Doubleword | 1.14s / 926ms | 2.46s / 2.20s |
| OpenRouter / Relace | 1.57s / 1.36s | 3.36s / 3.12s |
| OpenRouter / Baseten Fast | 1.79s / 1.55s | 9.53s / 9.29s |
| Claude Sonnet 5.5 | 1.26s / 1.03s | 5.03s / 4.77s |
| Claude Opus 5.5 | 1.42s / 1.19s | 3.62s / 3.38s |

Cells are wall / model time, median of five runs. Wall includes omp startup and tool execution; model time is omp's per-turn `message.duration`.

Baseten Fast's short numbers are dominated by cold starts: four of five arithmetic runs were 0.94-1.65s, the fifth waited 11.7s. All five write runs waited 4.5-7.9s for the first token.

## Longer outputs

One no-tool prompt asking for at least 800 words. Five runs per route, ten for Baseten to check its outlier.

| Route | Claim → measured | 1k tokens incl. TTFT |
|---|---:|---:|
| Baseten Fast | 603 → **788 t/s** | **2.93s** |
| Doubleword | 331 → 313 t/s | 4.31s |
| Relace | 201 → 191 t/s | 6.48s |
| DeepSeek direct | 161 → 171 t/s | 6.93s |

Claim is OpenRouter's 12 December figure; measured is my decode speed. "1k tokens" is first-token time plus 1,000 divided by decode speed, so different output lengths compare fairly.

First-token medians were 0.60s direct, 1.30s Relace, 1.31s Doubleword, and 1.54s Baseten. Baseten's median hides the problem: 2 of 10 runs waited 11.9s and 14.9s for the first token. Doubleword was consistent.

OpenRouter's long-output numbers were roughly right. Its short-turn numbers were not, because generation speed after the first token is only part of the wait. Baseten is the clearest case: very fast once it starts, very slow when it does not.

![OpenRouter provider table showing DeepSeek at 144 tokens per second and Doubleword at 195 tokens per second](/assets/openrouter-deepseek-providers.png)

*Live rows when I rechecked: DeepSeek 144 t/s and Doubleword 195 t/s. The claim column above is the earlier snapshot. The figures move. [Full size.](/assets/openrouter-deepseek-providers.png)*

## Decision

Use direct DeepSeek for short interactive turns: it starts first. Use Doubleword for long generation: 313 t/s, consistent, and 4.31s per 1,000 output tokens against 6.93s direct. Baseten Fast is faster when warm, but its cold starts make it a bad default. Relace is not worth it here: slower than Doubleword and barely faster than direct on long output.

## Method

- Short: arithmetic (one call) and one `write` call then `DONE` (two calls). Long: one no-tool call asking for 800+ words.
- Same omp flags, with `--thinking off`. OpenRouter pinned with `provider.only` and `allow_fallbacks: false`; Baseten sorted by throughput. omp's `upstreamProvider` confirmed every run.
- Claude ran through omp's Anthropic OAuth on a Max plan. All short runs returned the right answer.

## Caveats

Five runs per route (ten for Baseten long), one machine, one Thai network, one afternoon. The local model is `deepseek/deepseek-v4-flash`; the OpenRouter lanes use `deepseek/deepseek-v4.1-flash-1017`. Same family, not a proven identical snapshot. Cost is left out because Claude's figures would be list-price estimates, not Max-plan bills.
