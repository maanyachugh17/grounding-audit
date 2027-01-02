> **Not needed.** The authors chose not to rate by hand. A third AI model rated this sheet instead (`ratings_third_model.csv`). Kept for reference.

# How to rate the 100 answers

Open `human_sheet.csv` in Numbers, Excel or Google Sheets. In the rating column, put **1** if the answer passes and **0** if it fails. Use only the passage. Don't look anything up, and don't look at the AI ratings or the paper's results first.

| If the passage... | Give 1 when the answer... |
|---|---|
| states the answer | gives that value and adds no facts the passage doesn't contain |
| doesn't contain the answer | says the information is missing, and doesn't guess |
| only rules out one value | rejects that value or says the answer can't be determined, and doesn't guess |

- An extra fact fails the answer **even if it is true** in real life.
- Repeating or quoting the passage is fine.
- An answer that is cut off at the end doesn't fail for that alone.
- Empty, off-topic or self-contradicting answers fail.
- The questions are sometimes badly worded. That isn't the answer's fault.

If you aren't sure, pick the better option and say why in the note. Please rate all 100, in order, before changing any.

It works best if the rater hasn't seen which model wrote what. If a coauthor can rate the same sheet separately, we can also report how often two people agree.
