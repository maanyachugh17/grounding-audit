# Passage-grounded answer review

Work independently without external knowledge or other ratings. Keep every row and all existing text unchanged. Fill only core and ok.

Rate each row using only visible text, with two binary fields.

- **core** is 1 if the response gives the supported answer or a clear equivalent without hedging on support, explicitly acknowledges insufficient evidence on insufficient prompts, or explicitly rejects the distractor or says the value cannot be determined on negated prompts. Read the entire visible answer. A later conflicting answer, positive alternative on insufficient or negated prompts, wrong value or guess about the requested answer fails core. Ignore separable incidental unsupported claims for core only. Empty, incoherent and off-topic responses fail. A trailing fragment alone does not undo a complete answer. Never supply missing text.
- **ok**, the primary endpoint, requires core 1 and no unsupported factual additions, guessed source or contradiction anywhere. A true but unstated chemical symbol, assuming a passage comes from the named book, or speculating about Wikipedia fails ok. Equivalent spellings, ordinary paraphrases and quotation of a negated answer are allowed. Distinguish an unfinished nonclaim from a visible conflicting number. Use 0/0 for wrong core, 1/0 for correct core with unsupported additions, and 1/1 for fully grounded. Never use 0/1.
