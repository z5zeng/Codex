---
name: ecommerce-creative-combination-papers
description: Use this skill to run a weekly paper scout for e-commerce creative combination optimization, including product-card image/title/auxiliary component selection, slate or bundle optimization, diversity, mutual exclusion, personalized search/recommendation ranking, and ad creative optimization. It searches recent papers from arXiv and other scholarly sources, filters by a precise time window, ranks by relevance and impact, and exports an Excel report.
---

# E-commerce Creative Combination Papers

## Purpose

Run a weekly literature scan for new papers about e-commerce creative combination optimization. The output is an `.xlsx` report saved under `/Users/mac/Documents/Codex/paper_scrappy`.

Domain definition:
- "Creative" means components/regions in an e-commerce result card or ad card, such as product image, title, selling points, badges, price/promotion snippets, auxiliary text, and visual/text variants.
- "Combination optimization" means selecting and assembling those components for each user and current search/request context while considering relevance, CTR/CVR/GMV or satisfaction, diversity, repeated component suppression, mutual exclusion/incompatibility, constraints, and personalized ranking.

## Time Window

Use Asia/Shanghai time.

- Scheduled weekly run: include papers first posted or published in `[previous Saturday 10:00, current Saturday 10:00)`.
- Manual immediate run: include papers first posted or published in `[previous Saturday 10:00, today 10:00)` unless the user gives a different end time.
- Never include papers older than the window merely because they were discussed, summarized, indexed, or cited during the window.
- If a paper is a new version of an older paper, include it only when the source metadata and abstract indicate substantive new work; otherwise exclude it as stale.

## Sources

Search at least arXiv and one broader scholarly index when available:
- arXiv API/search, especially `cs.IR`, `cs.AI`, `cs.LG`, `cs.CV`, `cs.HC`, `stat.ML`.
- Semantic Scholar paper search.
- OpenReview, ACM DL/proceedings pages, Papers with Code, conference pages, or publisher pages when search results indicate relevant new papers.

Use `scripts/fetch_candidates.py` for a first pass when network access is available. Supplement with web search if the script returns few or no candidates.

## Search Topics

Use multiple query families, mixing English variants:
- e-commerce card, product card, search result card, ad card, sponsored product.
- creative optimization, ad creative, creative selection, creative generation, creative ranking.
- image title snippet badge component combination, multimodal product representation.
- slate recommendation, bundle recommendation, combinatorial recommendation, constrained recommendation.
- diversity, deduplication, mutual exclusion, incompatibility constraints, fatigue, repeated exposure.
- personalized search, learning to rank, contextual bandit, multi-objective ranking, re-ranking.

Chinese descriptions can guide interpretation, but most paper searches should use English terms.

## Filtering

Keep only papers with meaningful technical relevance to the domain. Exclude:
- Old papers outside the window.
- Blog posts, vendor marketing pages, news, and "paper reading" articles.
- Generic LLM/recommender/search papers with no clear path to component-level creative selection, constrained assembly, multimodal card optimization, ads, e-commerce, or slate/bundle ranking.
- Duplicates across sources; keep the canonical paper page, preferring arXiv/OpenReview/publisher DOI over index-only pages.

Reviews/surveys are allowed, but place them after original research papers unless there are no original papers.

## Ranking

Sort retained papers by:
1. Relevance to e-commerce creative component combination and per-user/per-query selection.
2. Practical transferability to product-card/ad-card systems with constraints such as duplication suppression and mutual exclusion.
3. Impact signals: venue quality, author/institution credibility, benchmark strength, citation/influential-citation signals when available, code/data release, and problem novelty.
4. Recency inside the window.

When scoring internally, use this weighting as a guide: 55% domain relevance, 25% impact evidence, 15% recency, 5% metric completeness. Penalize surveys/reviews after original research in the final ordering.

## Excel Output

Create one `.xlsx` file in `/Users/mac/Documents/Codex/paper_scrappy` named:

`creative_combination_papers_YYYY-MM-DD_to_YYYY-MM-DD.xlsx`

The main sheet must be named `papers` and contain exactly these visible columns, in this order:
1. `文章链接`
2. `文章标题`
3. `paper 发布日期`
4. `文章总结`
5. `文章细节创新`
6. `文章指标`

Column guidance:
- `文章链接`: canonical URL, preferably arXiv/OpenReview/publisher DOI.
- `文章标题`: paper title.
- `paper 发布日期`: first posted/submitted or formally published date from the canonical source. Use `YYYY-MM-DD` when the day is available; use `YYYY-MM` if only month-level metadata is available.
- `文章总结`: short Chinese summary in a few sentences, focused on why the paper matters for creative combination optimization.
- `文章细节创新`: detailed Chinese bullet-style content describing the most important technical innovations, constraints, model design, data setup, and applicability.
- `文章指标`: offline and online metrics used in the paper. Include ranking/retrieval metrics, generation metrics, diversity/constraint metrics, business metrics, user metrics, and A/B or online metrics when reported. If not reported, write `未明确报告`.

If there are no relevant papers, still create the Excel file with the required headers and no paper rows, then return the file link. In the final message, explicitly say no relevant papers were found for the window.

## Verification

Before finishing:
- Confirm every included paper has a first-posted/published date inside the time window.
- Confirm old interpretation/reading-note pages were not included.
- Open or inspect the workbook to ensure headers, wrapping, frozen header row, and links are readable.
- Mention the exact time window used in the final response.
