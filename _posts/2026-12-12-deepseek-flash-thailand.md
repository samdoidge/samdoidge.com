---
layout: post
title: "DeepSeek Flash: direct vs OpenRouter vs Claude"
meta: "Thailand · updated Dec 15"
---

**Short version:** direct DeepSeek at high thinking is my default. Particle AI Flex is the alternative I use for long agent runs. Direct Particle is cheaper again, but it is a separate account and pays Particle, not DeepSeek. Relace's cheap output is a trap on cache-heavy work.
{: .short}

* Contents
{:toc .contents}

Provider tables sell tokens per second. That is not what you feel. On a short turn you feel the first token. On a long run you feel the decode rate. On an agent loop you pay for the cache.

## Pricing with caching

My real traffic is 99.6% cache hits. Over 21 hours: 1.62M uncached input, 403M cache reads, 1.35M output, 1,475 requests. Cache reads were 53% of the bill, output 36%, input 11%. Direct DeepSeek cost about **$2.26**, or **$0.0015 per request**.

Applying each route's prices to that mix:

| Route | Real-mix cost | vs direct |
|---|---:|---:|
| Direct DeepSeek | $2.26 | baseline |
| Particle AI Flex | $2.29 | +1% |
| Relace | $2.68 | +18% |
| Doubleword | $3.17 | +40% |
| Ionstream | $5.41 | +139% |

Relace's output is 6x cheaper than direct, but its cache read is 2x direct's. On a 99% cache-hit agent loop it is 18% more expensive, not 5x cheaper. Output price only wins when output dominates and the context is small.

### Going direct to Particle

The OpenRouter price is not Particle's own Flex price. Particle's standard rates for DeepSeek V4.1 Flash are $0.05 input, $0.003 cached input and $0.90 output per million. Flex is 50% off, and off-peak is another 50% off before Flex. In my timezone the off-peak window is 08:30-16:00 ICT.

| Route | Input / cached / output | Real-mix cost | vs direct |
|---|---:|---:|---:|
| Direct DeepSeek | $0.15 / $0.003 / $0.60 | $2.26 | baseline |
| OpenRouter Particle Flex | $0.04 / $0.003 / $0.75 | $2.29 | +1% |
| Particle direct standard, peak | $0.05 / $0.003 / $0.90 | $2.51 | +11% |
| Particle direct Flex peak, or standard off-peak | $0.025 / $0.0015 / $0.45 | $1.25 | -45% |
| Particle direct Flex off-peak | $0.0125 / $0.00075 / $0.225 | $0.63 | -72% |

Direct is cheaper. The reliable sweet spot is direct **standard off-peak**: normal priority, no Flex queue, and the same price as Flex at peak. Direct Flex is the cheapest, but Particle says a direct Flex request can wait up to 15 minutes before returning 429, so it is for long runs, not interactive turns. Direct standard at peak is +11% and not worth it unless I need the speed. The catch: direct needs its own prepaid account, and it pays Particle, not DeepSeek. I have not moved the default yet; direct DeepSeek remains the support-the-model choice.

## Speed in practice

Short turns: direct starts in **0.37s**, Particle Flex 0.82s, Relace 1.00s, Ionstream 1.06s. Direct still feels fastest. Claude Sonnet and Opus are on the Max plan; they started at 1.26s and 1.42s in the first run and are excluded from cost.

Long outputs, no tools, 800+ words:

| Route | Decode | 1k incl. TTFT | Output $/M |
|---|---:|---:|---:|
| Ionstream | **591 t/s** | **2.59s** | $0.62 |
| Particle AI Flex | 550 t/s | 2.82s | $0.75 |
| Doubleword | 419 t/s | 3.32s | $0.84 |
| Relace | 201 t/s | 6.06s | $0.10 |
| Direct DeepSeek | 171 t/s | 6.93s | $0.60 |

Ionstream is the fastest standard-tier route. Particle Flex is close, on a flex queue. Relace is near the bottom and only wins on output price.

Real usage, from `omp stats` over 12-13 December:

| Metric | Particle Flex | Direct |
|---|---:|---:|
| Requests | 216 | 1,634 |
| Time to first token | 1.11s | 1.89s |
| Decode | **357 t/s** | 144 t/s |
| Duration | **2.72s** | 5.50s |
| Cache hit | 99.1% | 99.4% |
| Cost per request | $0.0016 | $0.0015 |

The flex lane held up on throughput: 216 requests at 357 t/s, at the same cost per request as direct. The catch is lower processing priority. When Particle is busy, the request waits. I pin it with `allow_fallbacks: false`, so a capacity failure is visible, not a silent reroute to a pricier provider.

That catch showed up on 13 December. One Particle Flex agent hit repeated 429s for about 26 minutes and exhausted 10 retries before recovering. The direct agent had none. OpenRouter's endpoint status stayed green, so this was Particle throttling the key, likely because two flex agents were running at once. Flex is for long runs, not interactive turns, and one at a time.

I now have omp fall back to direct DeepSeek on a 429. The switch is temporary: `fallbackRevertPolicy: cooldown-expiry` restores Particle after its cooldown expires, so a later turn tries the cheap lane again. If Particle is still throttled, it falls back again. The OpenRouter pin stays strict, so it never moves to another OpenRouter provider; the fallback is direct, at the same thinking effort. On a test one-shot, the flex request got a 429 and the same turn finished on direct in 0.4s. I also cap in-flight Particle requests to one, so two flex agents queue instead of colliding.

As of 14 December, the 429s continue but are fewer: 4 in that day's logs, down from 27 on 13 December. One session fell back at 13:54 ICT and was back on Particle by 14:15 ICT, so the fallback and revert both work in practice.

## What I run

Direct DeepSeek at high thinking is the default:

```yaml
# ~/.omp/agent/config.yml
modelRoles:
  default: deepseek/deepseek-flash:high
```

It starts first, it is cheapest on my cache-heavy traffic, and it pays DeepSeek directly. That last part matters to me: the default should support the model, not just a middleman. The OpenRouter lanes are for experiments.

The one alternative I actually use is Particle Flex for long agent runs:

```yaml
# ~/.omp/agent/models.yml (excerpt)
providers:
  openrouter-particle-flex:
    baseUrl: https://openrouter.ai/api/v1
    api: openai-completions
    apiKey: OPENROUTER_API_KEY
    models:
      - id: deepseek/deepseek-v4.1-flash-1017
        name: Particle Flex
        reasoning: true
        contextWindow: 1048576
        maxTokens: 32768
        cost: { input: 0.04, output: 0.75, cacheRead: 0.003 }
        compat:
          extraBody:
            service_tier: flex
            provider:
              only: ["particle-ai"]
              allow_fallbacks: false
```

```bash
omp --model 'Particle Flex'
```

The fallback and concurrency cap live in the main config:

```yaml
# ~/.omp/agent/config.yml
retry:
  fallbackChains:
    "openrouter-particle-flex/deepseek/deepseek-v4.1-flash-1017":
      - "deepseek/deepseek-v4-flash"
  rateLimitWalksChain: true
  fallbackRevertPolicy: cooldown-expiry
providers:
  maxInFlightRequests:
    openrouter-particle-flex: 1
```

For hard one-shots I raise thinking:

```bash
omp --thinking max
```

Max did not beat high on accuracy in [my own test](/deepseek-flash-high-vs-max): 126 runs, every answer right at both, and max spent about a third more reasoning tokens on the hard tasks. I use it only when I will read the reasoning. High is the default; low is worth testing for routine work.

I keep Relace for output-heavy batches with small context. I would use Ionstream if I needed standard-tier speed and was willing to pay 2.4x the real-mix cost. I stopped using Baseten Fast: 429s and cold starts.

## Decision

| Workload | Pick |
|---|---|
| Short interactive | Direct DeepSeek, high |
| Long agent run | Particle Flex, one at a time; 429s fall back to direct |
| Cheaper reliable daytime | Particle direct standard off-peak |
| Cheapest, can wait | Particle direct Flex off-peak |
| Standard-tier speed | Ionstream |
| Output-heavy batch | Relace standard |
| Hard one-shot | Max thinking |
| Avoid | Baseten Fast |

## Method and caveats

- Speed tests: 12-13 December, one machine, one Thai network. Long outputs are five runs for the original routes, two for the new ones. Same omp flags, thinking off, providers pinned.
- Real usage: `omp stats`, 216 Particle and 1,634 direct requests. Not paired; the task mix differs.
- Costs are omp estimates from listed prices. The real-mix table uses the 12 December token mix; a full day moves the totals, not the ranking.
- Claude runs on a Max plan and is excluded from the cost comparison. The model is `deepseek/deepseek-v4.1-flash-1017` on OpenRouter; DeepSeek's direct API calls it `deepseek-flash`, mapped to the same 1017 snapshot.
