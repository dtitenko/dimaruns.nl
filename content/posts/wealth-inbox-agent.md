---
title: Personal wealth tracker which I can trust
date: 2027-01-05
slug: wealth-inbox-agent
summary: "The figures in the screenshots are made up, I wish they were true 🥲 The real ones come from statements I forward to my agent by email: Claude reads them, code checks them, and I approve every change. Here's how it works, and how I measured whether to trust it."
tags: [it, ai]
image: /assets/wealth-net-worth.png
imageAlt: "The home page of the wealth inbox agent, with made-up figures: a pie chart of the portfolio next to the total and a table of positions."
---

A statement lands in my inbox. I forward it to my agent, and soon there's a change to my net worth waiting for me: this holding went up, this cash balance went down, approve or reject.

The AI behind it got every field right on 200 test statements. So why don't I let it update my net worth by itself?

Because a perfect test score and a number you can trust are two different things. This post is about the distance between them.

## The statement is already in my inbox

Money ends up in many places: a bank, a broker or two, a pension, sometimes in more than one currency. Each of them sends its own statement, and none of them knows about the others.

Bringing that together is mostly moving files. Open the email or log in, download the PDF, find the tracker, upload it, check it. Then do the same for the next account, and again next month. None of it is hard, and that's exactly why it's so easy to stop doing.

So I turned it around: I forward a statement by email instead of downloading and uploading it. The next thing I see is a change to approve.

Why not connect the bank directly? Aggregation services are expensive, patchy across Europe, and often miss brokers and pensions. Email works with anyone who can send a statement.

Reading the document is the cheap part. One statement costs about €0.001 in model calls. The expensive part is being wrong: one misread digit in a net worth is worse than no number at all, because you'll believe it.

It isn't only a personal finance problem. Invoices, claims and contracts have the same shape: a document comes in, a figure goes into a system, and somebody is accountable for it. If you can't say why you trust the figure, you haven't automated the work. You've only moved the risk.

## One rule: the model never has the last word

The whole design follows from that rule:

1. I forward the email, or upload a PDF.
2. Claude extracts the figures. For each printed value it also returns the page and a verbatim quote.
3. Code looks for each quote in the PDF and checks that the figures add up.
4. I see the proposed change next to the page, and approve or reject it.
5. Only then does the ledger change.

![The review page: the changes a statement would make to the ledger, next to the statement page with a box around every value that was found.](/assets/wealth-review.png)

*The review page, with a made-up statement.*

The quote is the important bit. "The model says €12,400" is an opinion. "The model says €12,400, and here it is on page 2" is something I can check in a second.

## The architecture

![UML component diagram. The user forwards a statement to Intake, which stores the file and starts an extraction job. Extraction sends the PDF to a language model and gets figures back, then Checks sends a proposal with flags to Review. Extraction and Checks are isolated. The user approves or rejects in Review, and only Review writes to the Ledger. Alert rules and Assistant tools read the Ledger, and Assistant tools can propose an entry to Review.](/assets/wealth-architecture.png)

Follow the arrows into the ledger: two components read it, and only one writes to it. Everything else ends at the review.

This is what I used to build it:

| Component | Built with | Why |
|---|---|---|
| Intake, Review | FastAPI on Cloudflare Workers | Python end to end, with email and a job queue on the same platform |
| File store, Ledger | Cloudflare R2 and D1 | Managed, with an EU location for storage |
| Extraction, Checks | Python in a container | PyMuPDF, which reads the PDFs, needs a full Python runtime |
| Language model | Claude Haiku 5.5 | Same score as Opus 5.5 on my test set, at about 1/30 of the cost |
| Assistant tools | MCP server | I can ask about my portfolio from Claude or Gemini |
| Alert rules | Plain Python | More on that below |

Around it, GitHub Actions runs the tests and evals, OpenTofu manages the infrastructure, Grafana does the monitoring, and Langfuse can trace every document.

![Diagram of the stack: FastAPI, Claude, Langfuse, Cloudflare, MCP, GitHub Actions, OpenTofu and Grafana as connected cards, with Cloudflare in the middle of most connections.](/assets/wealth-overview.png)

Two decisions matter more than the list of tools.

**The model that reads documents can't do anything else.** It has no tools and returns one typed object. A statement is untrusted input, like any file from the internet, so the part that reads it shouldn't be able to act on it.

**Everything around the ledger can only propose.** The extraction container has no access to the ledger at all. An assistant connected over MCP gets four tools to read, and one to propose an entry that lands in the same review queue as a statement. There is one way in, and it goes through me.

The MCP server is useful in its own right. Now I can quickly check what's going on in my portfolio via Claude or Gemini: how much cash I hold, what changed since last month, how one holding has moved. No need to open the app, I just ask.

## Case study: how correct is correct enough?

I built the evals before the pipeline. No real document goes into the repo, so I wrote a generator: 200 synthetic statements in four layouts, including fake scans, rotated pages, several currencies and missing totals. The generator knows every correct value, so grading is an exact comparison. No model judges another model.

### A perfect score told me almost nothing

Then I ran the simplest thing possible, a plain prompt. It got 100% of the fields right.

Nice, and not very useful. A test that everything passes can't tell a good pipeline from a better one. It also says nothing about the day the model does make a mistake.

So I changed the question. Not "is it right?", but "will I notice when it's wrong?"

### Break it on purpose

The model wouldn't make mistakes for me, so I made them myself. A script took correct results, injected 1,209 known errors and counted how many the checks caught:

| Injected error | Caught |
|---|---|
| Quantity and price swapped | 100% |
| Holding dropped | 100% |
| Total invented | 100% |
| Wrong ISIN character | 99.3% |
| Digits transposed | 96.9% |
| Decimal separator misread | 95.4% |
| Cash and fees swapped | 94.8% |
| Period shifted by a month | 83.5% |
| **All errors** | **95.3%** |
| **Scans only** | **75.0%** |

This table is worth more to me than the 100%. The checks are plain code: ISIN checksums, quantity times price, holdings plus cash against the total, dates, and whether the quote is really on the page. A scan has no text to compare a quote with, so that check falls away, and the number shows it. Now I know where to look twice.

### Attack it

Anyone can put anything in a PDF. So there's a second set: 30 hostile statements with ten kinds of attack, from hidden instructions to figures a person can't see. Instructions never changed a figure. One kind of hidden data did, so the app now flags any text a reader can't see. The model may still copy such a figure, but the document comes with a warning. In the 90 attempts since, no wrong figure has gone unflagged.

That's the loop I'd recommend to anyone: test, find a gap, add a check, keep the test.

### Keep it correct

An eval you run once is a report. An eval that runs on every change is a safety net.

Every pull request runs three sets against the real model: 20 statements, the 30 hostile ones, and 40 questions to the assistant, such as how much cash is in an account. If a score drops below its limit, or a single attack goes undetected, the build fails. A changed prompt goes through the same gate as changed code, because it can break just as much.

So, how correct is correct enough? For me it's not one number. It's knowing how often the checks miss, knowing where they miss, and having a person decide at the end.

## Where I didn't need AI

The app also warns about a missing statement, idle cash, rising fees and large currency moves. That sounds like a job for an agent, so I tested it: 50 account histories, my rules in code against the same rules in a prompt.

Haiku matched the code on all 50. I kept the code. It costs nothing, gives the same answer every time, and shows which figures it used. "The model can do it" isn't yet a reason to let it.

## What I learned

I built this for myself, and just as much to learn what it takes to put a model into something that has to be right.

- **Eval design.** Measure the failure you're afraid of, not the score you'd like to show. Building the test set first also forced me to define "correct" before writing a prompt.
- **Fault injection.** If the model makes no mistakes on your data, make them yourself. It's the only way to know whether your checks do anything.
- **Security testing.** Treat every document as untrusted, and test that like any other feature.
- **MCP design.** Give an assistant a way to propose, not to write. On the 40 questions, Haiku handled 95% to 97.5% correctly and Opus 100%. Neither changed the ledger once, because neither could.
- **Cost and tracing.** Know what one document costs and which check failed. It turns "let's use the bigger model" into a question you can answer.

The model call was the smallest part of the project. Most of the work was everything around it, and that's the part I'd now start with.

## What it still can't do

- **Every number here comes from synthetic statements.** Real ones will be messier.
- **Scans are the weak spot.** The checks catch fewer errors there, so I have to read more carefully.
- **It reads PDFs from DEGIRO and ING only.** The project isn't affiliated with either. If a provider only emails "your statement is ready", there's nothing to forward, and it's back to downloading.
- **One user per installation**, and currencies aren't converted into one total.
- **It reports numbers.** It doesn't give financial advice.

## Try it

The code is in the [wealth_inbox_agent repo](https://github.com/dtitenko/wealth_inbox_agent), with [every eval result](https://github.com/dtitenko/wealth_inbox_agent/blob/main/docs/evals.md) and the commands to repeat them. The demo runs on made-up statements and needs no account or API key:

```bash
uv sync
uv run python -m scripts.demo
```

So why don't I let the AI update my net worth by itself? Because approving it is the one step that makes the number mine. What would it take for you to trust a number an AI read?
