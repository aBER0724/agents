# Japanese University Admission Discovery Notes

This reference captures a reliable workflow for finding and verifying Japanese university graduate admission guidelines when the university site is JS-heavy or search results are noisy.

## Reliable discovery workflow

1. Use **Yahoo! Japan search** with Japanese keywords first.
   - Queries that worked well in this session:
     - `大学院 募集要項 内諾`
     - `大学院 募集要項 希望指導教員 事前連絡`
     - `大学院 入試 要項 PDF`
2. Open the search results page in the browser and inspect the DOM.
3. Use `browser_console` to extract the real target URLs from the result page:
   - Example expression:
     ```js
     Array.from(document.querySelectorAll('a')).map(a=>({text:a.innerText.trim(),href:a.href}))
     ```
   - Filter for domains and keywords like `募集要項`, `入試`, `PDF`, `研究科`.
4. Prefer official PDF/portal URLs over third-party summaries.
5. Download PDFs and search text for these keywords:
   - `内諾`
   - `事前連絡`
   - `事前相談`
   - `希望指導教員`
   - `指導教員`
   - `受験了承`
   - `許可印`
   - `研究室訪問`
   - `承諾`
   - `相談`
6. Distinguish these cases carefully:
   - `内諾` / `受験了承` / `許可を得る` = strong pre-application requirement.
   - `事前連絡` / `事前相談` = softer but still expected; often treated as a practical prerequisite.
   - `推奨` = not mandatory; do not upgrade it to a hard requirement.

## Useful session findings

- **明治大学 情報コミュニケーション研究科 博士前期課程**
  - No explicit `内諾` requirement found in the official募集要項.
  - Applicants fill in `希望指導教員`; the graduate school decides the final assignment.
  - For the doctoral course, the PDF says prior permission from the desired supervisor is recommended, and no permission seal is required.

- **青山学院大学 社会情報学研究科 博士前期課程**
  - Official PDF says to contact the desired supervisor in advance as a rule.
  - Deadline for advance contact is explicitly stated in the PDF.
  - Treat this as a practical pre-application requirement, even if it is not framed as a formal `内諾書`.

- **中央大学 理工学研究科**
  - The application materials state that before applying, the student must contact and consult the desired research supervisor about the research field.
  - This is not always labeled `内諾`, but it is a clear pre-application step.

- **法政大学 情報科学研究科**
  - The PDF explicitly requires obtaining the intended supervisor's `受験の了承` before registration/application.
  - This is effectively an `内諾`-level requirement.

- **立教大学 人工知能科学研究科 博士前期課程**
  - No explicit `内諾` / `事前連絡` requirement was found in the official guide searched in this session.

## Pitfalls

- Do **not** rely on guessed university URL paths. Many Japanese graduate schools move or redesign their pages frequently.
- Do **not** assume `希望指導教員` means mandatory `内諾`. The PDF wording matters.
- Do **not** collapse `推奨` into `必須`.
- If the PDF text is noisy, use the browser DOM or screenshot OCR rather than inventing a conclusion.
