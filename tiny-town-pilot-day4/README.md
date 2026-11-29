# Day 4: scoring and protocol
Run from repository root with Python 3 (standard library only):

    python3 tiny-town-pilot-day4/benchmark.py test
    python3 tiny-town-pilot-day4/benchmark.py prepare
    python3 tiny-town-pilot-day4/benchmark.py score response.json

Use prompt.txt and Day 2 numbered_tiles.png in a fresh chat. For the example-level condition use exactly the same prompt and atlas, plus Day 2 Sample.png. Do not provide answer keys or repository access. Record model/version, date, condition, raw response and any format repair. Use fresh chats for each condition. Save the JSON response separately per run. Missing/invalid answers are rejected rather than silently dropped; record failures and any formatting-only correction. No semantic corrections. The sample is an unlabeled contextual example, not a worked question-answer demonstration. Report macro F1 (equal category weight), per-class precision/recall/F1 and accuracy; micro F1 equals accuracy for complete single-label classification. Relationship accuracy is reported overall and by category. These are provisional labels and a small, non-independent question set; no generalization claims. IDs encode atlas positions, and question wording can provide cues. Future work should randomize IDs and test text-only controls. No model trials have been run.
