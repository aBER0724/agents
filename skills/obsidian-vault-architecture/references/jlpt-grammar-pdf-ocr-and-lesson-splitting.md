# JLPT Grammar PDF OCR & Lesson-Splitting

This reference captures the durable workflow for reconciling *新完全マスター N2 文法* textbook lesson headings with an existing Obsidian grammar vault when the same surface form appears in multiple lessons.

## Core rule

If the **textbook directory splits it by lesson**, the vault should also split it by lesson **when the semantic role differs**. The target is not abstract linguistic purity; the target is that `.base` grouped by `class` matches the textbook lesson structure the user studies from.

## Durable workflow

1. Use the textbook directory to identify the lesson where the form appears.
2. If the form appears in multiple lessons, inspect the **body page** for each occurrence.
3. Extract three anchors from the body page:
   - lesson title direction
   - one-line explanation / paraphrase
   - example sentence pattern / 接续
4. Decide one of two outcomes:
   - **Keep merged** if the directory itself presents them as one entry in one lesson.
   - **Split into separate notes** if the same form reappears in different lessons with different semantic roles.
5. When splitting, preserve the simpler/base filename for the earlier or more neutral lesson, and create semantic disambiguators for the others.

## Canonical examples from this session

### 1. `〜ものだ`
- `N2-23` → general truth / common-sense judgment
- `N2-24` → `〜ものではない` as advice / prohibition
- `N2-26` → `〜ものだ(回忆・感叹)` for nostalgic past habit / strong感叹

### 2. `〜ことだ`
- `N2-24` → advice / suggestion (`最好……`, `应该……`)
- `N2-26` → `〜ことだ(感叹)` for strong reaction / admiration / irony

### 3. `〜ものか`
- `N2-12` → `〜ものか・〜もんか` as strong negative judgment (`怎么可能……`)
- `N2-24` → `〜ものか(否定意志)` as strong negative intention (`绝对不打算……`)

### 4. `〜どころではない`
- `N2-12` → `〜どころではない・〜どころか` for degree gap / contrast (`岂止……`)
- `N2-18` → `〜どころではない(余裕がない)` for no bandwidth / not in a condition to do something

### 5. `〜まい`
- `N2-22` → `〜まい・〜ではあるまいか` for conjecture / softened opinion
- `N2-24` → `〜まい・〜（よ）うか〜まいか` for negative intention / hesitation

### 6. `〜だけに`
- `N2-17` → `〜だけに` for reason → natural consequence / stronger-than-usual state
- `N2-19` → `〜だけあって・〜だけ（のことは）ある` for evaluation (`不愧……` / `难怪……`)

## Keep-merged examples

If the textbook itself keeps them together in the same lesson, do not force a split just because the Japanese forms are slightly different.

- `〜わけにはいかない・〜わけにもいかない` → keep merged in `N2-18`

## OCR / extraction tips

- Whole-book PDF is useful for page-number authority and lesson navigation even when text extraction is weak.
- If PDF text layer is image-only, use rendered page images plus multimodal OCR.
- For this user, **directory-to-vault alignment beats minimal file count**. If a split is necessary to match the study workflow, split it.

## Naming guidance

Preferred disambiguation style:
- `(...语义)` rather than raw lesson numbers, unless two entries are still ambiguous after the semantic label.

Examples:
- `〜ものだ(回忆・感叹)`
- `〜ことだ(感叹)`
- `〜ものか(否定意志)`
- `〜どころではない(余裕がない)`

This keeps filenames readable while still matching lesson-specific meaning.
