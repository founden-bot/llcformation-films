# LLCformation.cc cost films

The source of the short films [LLCformation.cc](https://llcformation.cc) makes about what a US LLC costs.

- `films/abroad`: one film for founders who live outside the US, in English, Spanish, German, French and Italian.
- `films/svc`: nine films on what a formation service comes to over five years.

Each film is a page of HTML (`index.html`) drawn frame by frame, timed to its narration by `build.py`. The words are in `words.py`; every figure in the service films is computed from `films/svc.json`, the record of each service's list prices as read on its own page on 20 December 2026. The workflow `draw` builds every film and puts it on a release with its captions and cover.

The narration is AI generated. This is general information. LLCformation.cc is not a law firm, an accountant or a registered agent.
