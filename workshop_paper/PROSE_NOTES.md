# What accepted papers do, and what ours did

I read the openings, abstracts or results of a dozen papers closely and measured the main text of 33. They come from NeurIPS, ICML, ICLR, ACL, NAACL, EMNLP, AAAI and two workshops, and nine of them won or were runners-up for a paper award. Citations and math symbols were removed before counting.

| Habit | Accepted papers, median (middle 80%) | Ours before | Ours now |
|---|---|---|---|
| Colons per 1,000 words | 3.3 (1.8 to 5.8) | 1.9 | 0.0 |
| Paragraphs that open with a bold or italic label | 6% (0 to 37%) | 81% | 0% |
| Numbers per 1,000 words | 19 (12 to 31) | 74 | 52 |
| Average sentence, in words | 22 (19 to 25) | 15.8 | 19.7 |
| Sentences of eight words or fewer | 7% (4 to 12%) | 20% | 9% |
| Abstract length, in words | 183 | 321 | 247 |

The last column was measured on January 1, 2027, on the version pushed as `6b60f8f`. The paper still has more numbers and a longer abstract than most accepted papers.

So colons were not the paper's main problem. Labels at the start of paragraphs did the same job as colons, and the short, even sentences and the piles of decimals made it tiring to read.

## Why papers get praised

- **They overturn something people believe.** NeurIPS 2025 praised a negative finding about reinforcement learning, and ICML 2026 praised a paper for a counter-intuitive view. Ours has one too, since a score can rank edits well and still pick a harmful one.
- **They are well written.** ICLR 2025 ranked its award finalists on writing as well as on insight, impact and rigor. ICLR 2024 praised one paper for moving from an issue, to why it happens, to a fix.
- **They have one idea.** Simon Peyton Jones advises one clear idea per paper, an example before the general case, and the tone of someone explaining at a whiteboard.
- **They state their limits.** Neel Nanda's guide warns against overclaiming and hiding limitations.

## Rules I used for the rewrite

1. Open with an example a reader can picture, which here is the question about *The Stranger*.
2. Give each paragraph one point, and let the first sentence say it in plain words.
3. Join short sentences with because, although, since and so.
4. Put intervals in tables, and keep one or two numbers in a paragraph.
5. Say once whether a result was registered or exploratory, inside a normal sentence.
6. Cut labels, slogans and lists that could be sentences.

## Limits of this

These are habits of papers that were accepted, not proof of why they were accepted. I could not read OpenReview reviews, because the site asks for a human check. The paper list leans toward famous papers, and famous papers are not typical submissions.

## Sources

- [NeurIPS 2025 awards](https://blog.neurips.cc/2025/11/26/announcing-the-neurips-2025-best-paper-awards/), [ICLR 2025 awards](https://blog.iclr.cc/2025/04/22/announcing-the-outstanding-paper-awards-at-iclr-2025/), [ICLR 2024 awards](https://blog.iclr.cc/2024/05/06/iclr-2024-outstanding-paper-awards/), [ICML 2026 awards](https://blog.icml.cc/?p=1347)
- [Peyton Jones, How to write a great research paper](https://www.microsoft.com/en-us/research/academic-program/write-great-research-paper/), [Nanda, advice on writing ML papers](https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers), [Steinhardt, Advice for authors](https://jsteinhardt.stat.berkeley.edu/blog/advice-for-authors)
- Papers measured, by arXiv number: 1709.06560, 1803.02324, 1803.03635, 1810.03292, 1902.01007, 1902.10186, 1902.10811, 1909.03004, 1909.12475, 2005.04118, 2202.05262, 2204.04991, 2210.10760, 2301.04213, 2304.15004, 2305.04388, 2305.18290, 2306.03341, 2306.05685, 2309.03882, 2309.16588, 2310.13548, 2310.17623, 2402.10260, 2406.05946, 2406.11717, 2407.10490, 2407.12404, 2410.17245, 2501.17148, 2504.13837, 2505.06120, 2510.22954
