---
name: lesson-deck
description: Create or revise browser-based teaching decks from a lesson outline, source materials, or runnable exercises. Use for an IDE-style HTML deck, short code walkthroughs, or separate learner and presenter editions.
---

# Lesson Deck

1. Confirm the intended audience, learning outcome, time and available tools from the user's materials. Center the sequence on the task learners will perform and the result they can verify. For a revision, identify the existing generator and edit its source. Use this generator when starting a deck or when the user requests a migration.
2. Write a short chapter outline before expanding slides. Give each slide one job. Use a meaningful diagram for a relationship, a compact comparison for alternatives, and an exact excerpt for what learners will run. Move narration, teaching prompts and fallbacks into notes. In Korean, use ‘교육생’, keep titles compact and use plain verbs in instructions. If available, apply the requested Korean editing skill and preserve technical terms, measurements and commands.
3. Follow [the input reference](references/input.md) for the JSON, source paths and builder flags. Put confirmed sources on the slides they support. Date time-sensitive facts. Use assets reviewed for redistribution, with meaningful alt text, and check code against the actual learner-facing file and revision.
4. Build a standalone public HTML file with [build.py](scripts/build.py). When notes are requested, put them in a separate JSON file and explicitly generate a second edition in a separate directory. For the deck itself, share only the reviewed public output directory. If learners lack access to the source repository, provide the runnable exercise files and required inputs at a separate location approved for sharing, and link to them from the exercise slide.
5. Run the exercise from the instructions and review every slide at 1280×720, plus a narrow screen for responsive use. Use [the review checklist](references/review.md) to verify presentation interaction and that the public file contains no presenter notes.
