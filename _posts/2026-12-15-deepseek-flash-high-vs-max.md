---
layout: post
title: "High vs max on DeepSeek V4.1 Flash: 126 runs, no accuracy gain"
meta: "Thailand"
description: "21 tasks, three runs each at high and max thinking. Both got every answer right. Max spent 25% more reasoning tokens and took 19% longer."
---

**Short version:** there isn't much in it. `high` buys you slightly quicker results without losing accuracy. Keep `max` in reserve for trickier problems, where the extra thinking may be worth the wait.
{: .short}

<dl class="stats">
  <div><dt>Correct, at both efforts</dt><dd>63/63</dd></div>
  <div><dt>Reasoning tokens on max</dt><dd>+25%</dd></div>
  <div><dt>Wall time on max</dt><dd>+19%</dd></div>
</dl>

* Contents
{:toc .contents}

DeepSeek V4.1 Flash has a reasoning-effort knob: `low`, `high` and `max`. The obvious instinct is to leave it on `max` and never think about it again. But does `max` buy better answers on normal tasks, or is it mostly extra tokens and waiting?

I ran 21 tasks with checkable answers, three times each, at `high` and at `max`: 126 calls. I run [DeepSeek direct](/deepseek-flash-thailand), so that is what I tested.

## Results

Both efforts solved every task.

| Per call | High | Max | Max vs high |
|---|---:|---:|---:|
| Correct | 63/63 | 63/63 | same |
| Reasoning tokens, mean | 669 | 834 | +25% |
| Reasoning tokens, median | 255 | 266 | +4% |
| Wall time, mean | 3.32s | 3.96s | +19% |
| Wall time, median | 1.79s | 1.98s | +11% |
| Cost, mean | $0.00047 | $0.00057 | +22% |

All 126 calls cost about **$0.065**.

### Where the difference shows up

{% include charts/deepseek-flash-high-vs-max.html %}

What max added over high:

| Set | Tokens | Time | Cost |
|---|---:|---:|---:|
| 13 core tasks | +10% | +10% | +9% |
| 8 hard tasks | +36% | +29% | +32% |

- **On core tasks it is mostly noise.** One 4,125-token `max` run on the pandigital count makes up most of that 10%.
- **On hard tasks `max` does think more.** The smallest number with 1,000 divisors took 4,854 tokens against 3,270, and 17.9s against 12.6s. Both were right every time.
- **It is not always more.** On meeting rooms and the 100-divisor task, `high` spent more than `max`. Effort looks like a ceiling, not a token budget.
- **Single runs tell you little.** One meeting-rooms run at `high` spent 1,493 reasoning tokens. Another spent 144.

### Hard tasks

Averages of three runs, high / max. Every run was correct.

| Task | Tokens | Time |
|---|---:|---:|
| Wildcard matching<br><small>19 tests</small> | 242 / 422 | 1.67s / 2.62s |
| Minimum window substring<br><small>16 tests</small> | 250 / 372 | 1.96s / 2.30s |
| Longest valid parentheses<br><small>15 tests</small> | 47 / 116 | 1.14s / 1.37s |
| Chance HHTH comes before THHH<br><small>5/12</small> | 1,302 / 1,914 | 5.92s / 8.44s |
| Binary strings of length 30, no 11 or 000<br><small>7,739</small> | 1,740 / 1,964 | 6.10s / 6.63s |
| Smallest integer with 1,000 divisors<br><small>810,810,000</small> | 3,270 / 4,854 | 12.57s / 17.91s |
| Labelled trees on 5 vertices, diameter 3<br><small>60</small> | 231 / 193 | 1.73s / 1.71s |
| Five-house logic puzzle<br><small>Ben</small> | 745 / 828 | 3.87s / 4.01s |

### Core tasks

| Task | Tokens | Time |
|---|---:|---:|
| Integers to 1,000 divisible by 3 or 5, not 7<br><small>401</small> | 136 / 149 | 1.31s / 1.33s |
| Truth-tellers and liars<br><small>Bob and Carol</small> | 309 / 230 | 1.94s / 1.75s |
| Python generator `close()`<br><small>cleanup, then StopIteration</small> | 206 / 263 | 1.72s / 2.01s |
| Smallest n divisible by 13, n + 1 a square<br><small>143</small> | 162 / 155 | 2.15s / 1.42s |
| Longest substring without repeats<br><small>8 tests</small> | 187 / 82 | 1.44s / 1.25s |
| Integers to 100,000 with a digit 7<br><small>40,951</small> | 199 / 182 | 1.55s / 1.55s |
| Chance 7 comes before 8 on two dice<br><small>6/11</small> | 102 / 108 | 1.52s / 1.83s |
| Minimum meeting rooms<br><small>6 tests</small> | 836 / 729 | 4.54s / 5.55s |
| Domino tilings of a 3 x 12 grid<br><small>2,131</small> | 173 / 262 | 1.32s / 1.86s |
| Smallest integer with 100 divisors<br><small>45,360</small> | 960 / 764 | 3.87s / 3.29s |
| Expected cycles in a permutation of 10<br><small>7381/2520</small> | 167 / 135 | 1.45s / 1.54s |
| 0-9 pandigitals divisible by 11<br><small>285,120</small> | 2,475 / 3,118 | 9.77s / 11.62s |
| Regex matching with `.` and `*`<br><small>20 tests</small> | 305 / 674 | 2.15s / 3.27s |

## What to choose

**Use `high` as your default.** It matched `max` on every answer, and it was cheaper and quicker on the hard set. For everyday coding questions, explanations and small one-shots, I saw nothing to gain from `max`.

**Reach for `max` on trickier problems,** when a wrong answer is expensive and the task has many steps: subtle algorithms, edge-case-heavy parsing, combinatorics, planning. It does think harder there. Just don't expect an automatic accuracy bump. Here it didn't provide one.

**Don't choose on cost.** The gap is a hundredth of a cent a call. Choose on waiting time, and on whether the task needs the thinking.

In `omp`, the default role is DeepSeek's own alias, at high:

```yaml
# ~/.omp/agent/config.yml
modelRoles:
  default: deepseek/deepseek-flash:high
```

For a hard one-shot, I raise it:

```bash
omp --thinking max
```

## Speed

Effort changes how much the model thinks, not how fast it writes. I measured this separately with `omp bench` on 15 December. These are medians.

| Route | Thinking | First token | Decode | 1k tokens |
|---|---|---:|---:|---:|
| Direct | off | 0.36s | 155 t/s | 6.84s |
| Direct | high | 0.27s | 185 t/s | 6.01s |
| Direct | max | 0.32s | 183 t/s | 5.83s |
| Particle Flex | off | 0.57s | 200 t/s | 5.62s |

First token is from short chats, 10 runs a row (5 for Particle). Decode, and the time to 1,000 tokens, are from long outputs: 8 to 13 runs on direct, but only 3 on Particle, so read that row loosely. Both routes have a slow tail: four direct runs waited about 2s for a first token, and one Particle run waited 4.1s.

## Method and limits

- **Setup:** `deepseek/deepseek-flash` direct, through `omp v19.6.1`. Single turn, no tools, skills or context files, and the same neutral system prompt. Order alternated between trials.
- **Grading:** an exact answer, or code run against tests. I checked every expected answer separately in Python. My grader first marked six correct dice answers wrong because they were written in LaTeX; I regraded those.
- **Timing:** wall time is the whole command, including `omp` starting up.
- **Ceiling effect:** both efforts got everything right, so this measures time and tokens, not the limit of what `max` can do. A harder, multi-turn or agentic test could still split them.
- **Small sample:** three runs a task, one model, one route, one network. Read it as a direction.

[Every run as a CSV](/assets/data/deepseek-flash-high-vs-max.csv).

The takeaway isn't that `max` is bad. Reasoning effort is a compute knob, not a quality switch. Start at `high`, keep `max` in your back pocket, and measure your own workload.
