---
layout: post
title: "DeepSeek Flash: no better route than direct"
meta: "Thailand · updated Dec 19"
description: "I tried every OpenRouter route for DeepSeek V4.1 Flash at or under direct's price. The faster and cheaper ones kept refusing requests, and switching away costs more than it saves."
---

**Short version:** I use a Claude subscription and top it up with DeepSeek Flash. I'd heard people route DeepSeek through OpenRouter to get more for their money, so I tried it. There was no better route. The faster and cheaper ones kept refusing requests, and falling back means sending the whole context again. I'm back on DeepSeek direct.
{: .short}

<dl class="stats">
  <div><dt>Fireworks' speed vs direct</dt><dd>1.4x</dd></div>
  <div><dt>Refusal spells in 35 min</dt><dd>3</dd></div>
  <div><dt>To resend my context on a switch</dt><dd>$0.05</dd></div>
</dl>

## What I tried

DeepSeek put out V4.1 Flash 1214 on 14 December. I pinned each OpenRouter route at or under direct's price and timed it against direct from Thailand.

| Route | Cost on my day | 1k tokens | Refused |
|---|---:|---:|---|
| **DeepSeek direct** | **$2.26**<br><small>$4.52 at peak</small> | **6.8s** | none |
| Fireworks | $2.26 | 4.5s | 3 spells |
| Fireworks Spot | $1.13 | 4.8s | 34 min |
| Fireworks Spot Flex | $0.47 | 8.7s | none |
| Cloudflare | $0.57 | 11.7s | none |
| Ionstream | $2.33 | 6.1s | none |
| Particle | $2.33 | 6.3s | 26 min (flex, 13 Dec) |

## What I found

- **Faster meant refusals.** Only Fireworks and Fireworks Spot were clearly quicker than direct, and both refused for minutes at a time with a 429, "temporarily rate-limited upstream". The limit is OpenRouter's shared quota with the provider, so it runs out for everyone at once.
- **The reliable ones weren't better.** Spot Flex and Cloudflare are cheap but slower than direct. Ionstream and Particle cost about the same and are only quicker within the noise.
- **Falling back costs more than it saves.** My agent turns carry about 318k tokens of context, 99% cached. A switch makes the other provider read all of it fresh: about $0.05, against $0.001 for a cached turn. Three refusal spells in 35 minutes can eat the whole saving. My agent, omp, also sat out the 60-second retry instead of switching until I patched it.
- **Peak pricing doesn't change it.** Direct now costs double in DeepSeek's peak hours, which is most of my working day. Fireworks would have saved me about $0.90 on 18 December. Not worth a stalled turn.
- **The week before told the same story** on the older 1017 model. The fast routes cost more or refused, and Relace's cheap output lost to its dearer cache reads.

DeepSeek is my supplement, not my main tool, so I want it to just work. Direct is one line of config, and it never refused.

## Method

- Saturday 19 December, 05:39-05:44 UTC, from one Mac on a Thai network. Thinking off, each route pinned with fallbacks off, three 1,000-word outputs per route. "1k tokens" is first token plus 1,000 tokens at the measured speed.
- Costs are list prices applied to one real 21-hour day of my agent traffic: 1.62M uncached input, 403M cache reads, 1.35M output. OpenRouter billed exactly list.
- Refusals are what my own requests met between 05:48 and 06:22 UTC, on a quiet weekend. Weekdays may be worse.
- [Every run as a CSV](/assets/data/deepseek-flash-routes-1214.csv). The earlier comparison, with more routes and Claude, is [the 15 December version](https://github.com/samdoidge/samdoidge.com/blob/bbd0a5f/_posts/2026-12-12-deepseek-flash-thailand.md).
