---
report: 2026-12-08-four-day-week/index.html
created: 2026-12-08
title: 2026-12-08-four-day-week
schema: annotate/2
---

# Annotations — 2026-12-08-four-day-week

## 1. [answered] under "1 What the trials measured"

> +35% against an earlier period, untested

**Prompt:** Is the 35% wrong, then? It's the number I keep seeing quoted.

**Agent:** Not wrong, but it answers a different question. It compares revenue during the trial with an earlier six-month period, across 24 of the 61 companies, and the report gives no test of whether the rise is more than noise. Measured from the start of the trial to its end, revenue rose 1.4%. Neither figure is output per hour. The detail is in [[four-day-week-and-output]].

```json
{"id": "a1", "scope": "selection", "section": "1 What the trials measured", "selector": {"exact": "+35% against an earlier period, untested", "prefix": "ue, 23 firms+1.4% start to end; ", "suffix": " Germany, 2024, 41 organ"}, "position": {"start": 997, "end": 1037}}
```

## 2. [answered] under "1 What the trials measured"

> Microsoft Japan's four-day week raised productivity by 40%.

**Prompt:** Where did the 40% come from, and who withdrew it?

**Agent:** From Microsoft Japan's own press release of 2019-10-31: sales per employee in August 2019, when the offices closed on all five Fridays, against August 2018. One month, per head, with new meeting rules in the same month and no control group. A notice the company added on 2019-11-08 says the figure is not a result of the trial alone, and moves it out of the results. See [[microsoft-japan-40-percent-figure-is-not-a-trial-result]].

```json
{"id": "a2", "scope": "selection", "section": "1 What the trials measured", "selector": {"exact": "Microsoft Japan's four-day week raised productivity by 40%.", "prefix": "st a control group. Withdrawn ", "suffix": " The figure was sales per employ"}, "position": {"start": 1635, "end": 1694}}
```

## 3. [answered] under "3 What research on hours predicts"

> The reorganisation that comes with the trials is the likeliest reason

**Prompt:** Could a firm get the same gain without cutting the week?

**Agent:** Probably much of it. The trials reorganise work at the same time: meetings cut, tasks dropped, a faster pace with no more workload. None of that needs a shorter week, and no trial separates the two, so how much of the gain is owed to the day off is unknown. See [[four-day-week-trials-bundle-a-reorganisation]].

```json
{"id": "a3", "scope": "selection", "section": "3 What research on hours predicts", "selector": {"exact": "The reorganisation that comes with the trials is the likeliest reason", "prefix": "wer hours beats the prediction. ", "suffix": ", and a five-day firm could make"}, "position": {"start": 2901, "end": 2970}}
```
