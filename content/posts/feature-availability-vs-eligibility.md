---
title: "Features: What can I do, and how can I get access?"
date: 2026-12-31
slug: feature-availability-vs-eligibility
summary: Every locked button raises two questions. Answer them as one and it hurts sooner than you'd think. Feature availability and feature eligibility, from a naive implementation to one that scales.
tags: [it, product]
image: /assets/feature-access-cover.png
imageAlt: "Two panels side by side. Availability: what can I do? The answer is yes, or no and why. Eligibility: how can I get access? The answer is the options open to me."
draft: true
---

Meet Sam. Sam is a financial adviser, and a client meeting starts in ten minutes. The client's portfolio is open in a wealth management tool, and Sam wants a second opinion on it from the AI financial advice feature. They find the button and click it. It's locked.

Sam now has two questions, in this order:

1. **What can I do?** Is this feature mine to use right now?
2. **How can I get access?** If it isn't, what would change that?

The first is about **availability**. The second is about **eligibility**. They sound like the same question asked twice, and it's tempting to build them that way. This post follows one feature from a naive implementation, through a better one, to an approach that scales.

## A lock doesn't explain itself

From where Sam sits, a locked button is a locked button. Behind it, there can be very different stories.

![One locked "Get AI advice" button leads to four possible reasons: your role, your company's settings, your plan or add-on, and your license.](/assets/feature-access-locked-button.png)

If Sam can only view the portfolio, the colleague who manages it can help. If compliance had the feature switched off, no amount of money will turn it on. If it's missing from the plan, a trial might solve it before the meeting starts.

Show the same "Upgrade now" pop-up in all four cases and you'll be wrong in at least two of them. Worse, you'll be asking for money in exchange for nothing.

## Availability: what can I do?

Availability is about the present. Given who Sam is, where they are and what their firm has, can they use this feature now?

Many things have a say in that: Sam's role on the portfolio, company settings, the plan, the license, whether the feature has been rolled out to them yet. Sam doesn't care about any of these. Sam cares about the result.

![A user passes through five gates: role, company settings, plan and add-ons, license, and rollout. If all are open the answer is yes. If one is closed the answer is no, with the reason.](/assets/feature-access-availability-gates.png)

A good answer has two parts: **yes or no**, and if it's no, **why**. The "why" matters, because a bare "no" leaves Sam stuck, and leaves the product guessing about what to say next.

What availability doesn't do is give advice. It tells you the door is locked and which lock it is. It doesn't hand out keys.

## Eligibility: how can I get access?

Eligibility is about the next step. Sam can't use this today, so which ways in are open to them?

![Four open doors: start a trial, buy the add-on, upgrade, and ask an admin.](/assets/feature-access-eligibility-doors.png)

The answer is a list of things Sam can do. The list is personal: an admin can buy, while a member may have to ask. Someone who has just finished a trial won't be offered the same one again the next morning. And sometimes the list is empty, which is a perfectly valid answer.

Let's make it concrete. AI financial advice comes with the Professional and Enterprise plans, and firms on the paid Starter plan can buy it as an add-on. Say Sam's firm is on Starter, and Sam is an admin who can buy things. When they click the button, the product asks the server how Sam can get access. The server knows Sam's plan, what can be added to it and what lies above it, so it returns every option that applies:

```text
Sam asks: how can I get access?

server answers:
    eligible: yes
    options:
        - buy the AI financial advice add-on
        - upgrade to Professional
        - upgrade to Enterprise
```

The paywall takes that list and shows it. Three options, three cards, and Sam picks the one that fits.

![Sam, on the Starter plan, asks how to get access. The server answers with three options: buy the add-on, upgrade to Professional or upgrade to Enterprise. The paywall shows all three, each with its own button.](/assets/feature-access-paywall-options.png)

The paywall doesn't decide anything. If the feature came only with Enterprise, one option would come back, and the same paywall would show one card. If a trial were on offer, it would simply be one more option on the list. Sam never sees an offer that doesn't apply to them, because it was never in the answer.

Think of a marathon. Availability is whether you have a bib for Sunday. Eligibility is whether you can still get one: general entry, a charity spot, a qualifying time. Not having a bib tells you nothing about which of those are open to you.

## Four situations, not two

Put the two questions together and you get four situations, each needing a different experience.

![A two by two grid. Available with options: use it, and keep it. Available without options: just use it. Not available with options: show the door. Not available without options: be honest.](/assets/feature-access-two-questions-matrix.png)

The bottom row is where products tend to go wrong. Both people see a lock, but one has a way in and the other doesn't. If your system only knows "locked", it can't tell them apart. One gets no help, or the other gets a sales pitch for something they can't have.

## From naive to scalable

Two separate answers aren't the obvious design on day one. Two simpler ones come to mind first, and each makes sense until it doesn't.

### The naive implementation: every page is a detective

The simplest design lets each feature work out access for itself. The portfolio page checks a few things, the reports check a few more, and the server has its own opinion. Each new feature copies the checks from a similar one or starts from scratch.

It's quick to build, and with one feature and two plans it's perfectly fine. Then the product grows.

![Before: four entry points (portfolio, reports, AI panel and server) each connect to most of the five sources, in a tangle with some links missing. After: all entry points connect to one answer, which connects to all five sources.](/assets/feature-access-scattered-to-single.png)

Look closely at the left side: some lines are missing. That's what happens when the same rule lives in many places. One copy gets updated and another doesn't, and Sam finds a button that looks fine on the portfolio page and is locked in the reports.

Even when the checks agree, all they can say is yes or no. Nothing can tell Sam *why*.

### The better approach: one answer, with a reason

The next step is to gather the checks in one place. Every part of the product asks the same question and gets the same answer, with a reason attached. That's feature availability.

It's a big step. Pages stop being detectives, they stop disagreeing, and a "no" finally comes with an explanation.

The trouble starts with add-ons and trials, such as the ones for AI financial advice. Now a "no" has to lead somewhere: offer a trial here, suggest an upgrade there, tell this person to talk to their admin.

One place already knows why access is denied, so the offers tend to land there too. The reasons begin to grow. "The add-on is missing" becomes "the add-on is missing, so suggest a trial", then "the add-on is missing, so suggest a trial, but this person isn't an admin".

Read that last one again. It's not a reason anymore. It's a reason, an offer and a job title in a trench coat.

![Four reasons and four offers in one mixed answer give up to sixteen combinations. Kept as two separate answers they give eight.](/assets/feature-access-reasons-times-offers.png)

The numbers are only an illustration, but the shape is real. Mix the two and each new offer multiplies with the reasons you already have. It's also a poor fit for a simple truth: people often have *more than one* option. A single reason can't say "you could start a trial, or upgrade, or buy it".

### The scalable approach: two questions, two answers

The fix is to let each side answer one question. Availability goes back to explaining **why you can't use a feature**. Eligibility takes over **how you can get it**.

That's what makes it scale. A new offer is one more option on the eligibility side, and a new restriction is one more reason on the availability side. Neither has to know about the other.

![A user clicks a feature. Availability asks: can I use it? If yes, it just works. If no because of plan, add-on or license, eligibility asks: how can I get it? It leads to a trial, upgrade, purchase or request, or to an explanation if there are no options.](/assets/feature-access-decision-flow.png)

In pseudocode, the whole idea fits on a napkin:

```text
when Sam clicks a feature:

    answer = what can Sam do?

    if answer is yes:
        open the feature

    else if the reason is about plan, add-on or license:
        options = how can Sam get access?

        if there are options:
            show them
        else:
            explain the reason

    else:
        explain the reason
```

Notice what isn't there: no list of plans, no special case for admins, no trial rules. The screen Sam looks at doesn't need to know them. It asks two questions and shows the answers.

## Same lock, different doors

Here is what it looks like for one feature. These are five people looking at AI financial advice, each from a different firm. Let's leave trials out of it for a moment.

![On a Free plan: not available, move to a paid plan first. Admin on Starter: not available, buy the add-on or upgrade. Member on Starter: not available, ask an admin. Member on Professional where the firm switched it off: not available, no options, so explain why. Member on Professional: available, nothing to do.](/assets/feature-access-same-lock-different-doors.png)

Four of the five get the same "no". If the product stopped at availability, they'd all see the same screen. The last column is what turns a wall into directions. For the fourth person, whose firm is already on Professional but has switched the feature off, it does something just as useful: it stops the product from selling them a plan they already pay for.

## When the two questions meet: the reverse trial

The split earns its keep with a different kind of trial, one where the two answers have to work together.

A classic trial asks Sam to decide before they've seen anything: here's a lock, here's an offer, press the button to begin. A **reverse trial** turns that around. The feature looks open. Sam asks for advice on a portfolio, and the trial starts by itself, with a limited number of tries.

![Opt-in trial: see a lock, read the offer, start the trial, use it. Reverse trial: see the feature, use it and the trial starts by itself, see what's left, decide.](/assets/feature-access-reverse-trial.png)

Say AI financial advice gets one: three portfolios for free. Now ask the two questions before that first click. What can Sam do? Strictly speaking, nothing: they don't have the feature yet. How can they get access? By starting a trial, right now, with no approval needed.

So the feature is shown as open *because Sam is eligible*, even though it isn't available:

```text
feature looks open if:
    Sam can use it
    or Sam can start a trial right now

on first use:
    if Sam can't use it yet, start the trial
    then do what Sam asked for
```

With one mixed answer, this would have been one more special case. With two, it's a single "or".

A trial with a limited number of tries also brings in a third question: **how much is left?** Follow all three through the life of a trial and you can see they don't move together. "Buy" here means either the add-on or an upgrade.

![Before the trial: not available, can start a trial or buy, three tries on offer. After the first try: available, can buy, two of three left. After the last try: still available on paper, can buy, zero left. Trial closed: not available, can buy.](/assets/feature-access-trial-lifecycle.png)

The third column is the sneaky one. Sam has used the last try, but the trial hasn't officially closed yet. The feature is still theirs on paper, with nothing left to spend. Skip that moment in your design and Sam will find it for you.

The last column matters too. The feature is locked again, just as it was at the start, but the trial is no longer on offer. Same lock, different doors.

## What to take from it

| | Availability | Eligibility |
|---|---|---|
| **The user asks** | What can I do? | How can I get access? |
| **It is about** | Right now | The next step |
| **The answer** | Yes, or no and why | A list of options, maybe empty |
| **It changes when** | Your role, settings, plan or license change | Your options change |
| **Done badly** | Locks nobody understands | Offers nobody can use |

If you're building something similar, keep these in mind:

- **Start with the user's question.** The naive design follows the systems you have. The scalable one follows what Sam wants to know.
- **Always say why.** A "no" with a reason can be explained. A bare "no" can only be apologized for.
- **Don't let reasons turn into offers.** When the name of a reason has the word "suggest" in it, you have two answers sharing one coat.
- **Treat "no options" as a real answer.** An honest explanation beats an upgrade button that leads nowhere.

And Sam? They clicked, the trial started, and the second opinion was there before the client was. They never heard the words "availability" or "eligibility". That was the point.
