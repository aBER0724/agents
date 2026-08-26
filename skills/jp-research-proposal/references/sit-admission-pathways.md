# SIT Graduate Admission Pathways vs IGP

## Key Distinction

**IGP (Innovative Global Program)** is an **undergraduate-only** program at SIT's College of Engineering. It is NOT a graduate/master's admission pathway.

- IGP targets: International high school graduates, students from partner universities
- IGP features: 4-year bachelor's degree, all-English, Research-Based Learning from year 1
- IGP website: https://igp.shibaura-it.ac.jp/

## SIT Master's Admission Pathways

For graduate school (修士), international students choose between:

### 1. 留学生特別選抜 (SSFS — Special Selection for International Students)
- **Language**: English acceptable, no Japanese exam
- **Selection**: Document screening + online oral examination
- **No written subject exams** (専門科目筆記試験なし)
- **Pre-consultation**: Mandatory (事前相談, via TAO system)
- **Intake**: April or September
- **Best for**: International students without strong Japanese proficiency
- **2026 Fall SSFS timeline**: 事前相談 deadline 4/24, 出愿 5/18-5/29, exam 6/26, results 7/9

### 2. 一般選抜 (General Entrance Examination)

**⚠️ Critical correction (confirmed from 2026 Fall official guideline)**:
- **Fall (秋期) 一般選抜**: Same format as SSFS — 書類審査 + 口述試験 only, NO written 専門科目 exam
- **Spring (春期) 一般選抜**: May include written exams (専門科目 + 外国語) — check the specific year's guideline
- **Language**: Primarily Japanese; requires JLPT N2+ for practical success
- **Pre-consultation**: Also mandatory via TAO system
- **Intake**: April (春期) and potentially September (秋期)
- **Selection method (Fall)**: Identical to SSFS (document screening + oral exam), only difference is language
- **Exam content (電気電子情報工学専攻 Fall)**: 25 min oral — 志望理由 ~3 min, 卒業研究 ~9 min, 研究計画 ~3 min, Q&A 10 min

### What's the same between 一般 and SSFS
- Same exam date, same selection method (書類 + 口述)
- Same pre-consultation requirement via TAO
- Same exam fee (¥35,000)
- Same tuition fees
- Same 入学定員 for the major (電気電子情報工学専攻: 200人 for 2026)

### What's different
- **Language**: 一般 uses Japanese documents and oral exam; SSFS uses English
- **JLPT**: 一般 requires N2+; SSFS does not
- **English test**: SSFS requires it; 一般 does not (but SIT students use SIT Portfolio TOEIC)
- **Intake timing**: SSFS has September option; 一般 spring intake is April only

### ⚠️ Unknowns
- Whether 一般 and SSFS share the same capacity quota (同一の定員プール) or have separate quotas is **NOT publicly disclosed**. Do NOT assert either way without official confirmation.

### ⚠️ Document Language Consistency (Critical Pitfall — confirmed by real experience)
- SIT requires **ALL application documents to be in the same language as the chosen track**: Japanese for 一般入試, English for SSFS
- If a professor or 入試課 points out language inconsistency in submitted documents, you must **resubmit ALL documents in the correct language** — partial correction is not accepted
- If switching tracks (e.g., originally submitted Japanese documents but need to switch to SSFS/English), everything must be redone from scratch: 志望理由書, 研究計画書, 履歴書 — the whole package
- This also applies to 事前相談 documents: 一般 track requires JLPT N2+; SSFS track requires TOEIC/TOEFL and does not require JLPT
- **Real example from user's experience**: Professor noticed that the research plan was submitted in English while the applicant was planning to apply via 一般入試 (Japanese track). Professor instructed: either switch to SSFS (English track) and resubmit everything in English, or stay in 一般入試 and resubmit everything in Japanese with JLPT N2+ certificate.

## Common Confusion Points

1. **"IGP vs 一般入試"**: Invalid comparison for master's. IGP is undergraduate. Correct comparison is **SSFS vs 一般入試**.
2. **"Fall 一般入試 has written exams"**: WRONG for 2026. The Fall 一般選抜 uses the same 書類+口述 format as SSFS. Written 専門科目 exams may only exist in Spring intake.
3. **"SSFS is easier/less competitive"**: No data to support this. SIT does not publish pass rates by track.

## SIT Website Notes

- SIT's main site restructured: `/examinee/grad/` and `/admissions/graduate/` paths return 404
- Correct paths: `/examinee/graduate/guideline.html` (JP guideline), `/en/study/graduate/guideline.html` (EN guideline)
- IGP site (igp.shibaura-it.ac.jp) is separate from graduate admissions
- Graduate admission info is under 入学案内 → 大学院入試 on the Japanese site
- The EN guideline (General + SSFS combined) URL pattern: `/assets/EN%202026Fall%20Application%20Guideline_General%EF%BC%86SSFS_1.pdf`
- The JP guideline (一般入試 only) URL pattern: `/assets/JP%202026Fall%20Application%20Guideline_General.pdf`
- PDF text extraction: use pymupdf (`fitz.open()`), NOT pdftotext CLI (not installed)

## Official 2026 Fall Guideline URLs (confirmed working)

- JP 一般入試: `https://www.shibaura-it.ac.jp/assets/JP%202026Fall%20Application%20Guideline%20_General.pdf`
- EN General+SSFS (combined): `https://www.shibaura-it.ac.jp/assets/EN%202026Fall%20Application%20Guideline_General%EF%BC%86SSFS%20_1.pdf`
- JP 社会人入試: `https://www.shibaura-it.ac.jp/assets/JP%202026Fall%20Application%20Guideline_Working%20Adults_1.pdf`
- EN 社会人入試: `https://www.shibaura-it.ac.jp/assets/EN%202026Fall%20Application%20Guideline_Working%20Adults_1.pdf`
- 2027 Spring 一般(1次): `https://www.shibaura-it.ac.jp/assets/JP%202027_1st%20Application%20Guideline%20_General.pdf`
- EN 2027 Spring General+SSFS: `https://www.shibaura-it.ac.jp/assets/EN%202027%201st%20Application%20Guideline%20General%EF%BC%86SSFS.pdf`
- 教員リスト(2026秋): `https://www.shibaura-it.ac.jp/assets/2026年度秋入学%20修士課程%20教員リスト_2.pdf`
- 教員リスト(2027春): `https://www.shibaura-it.ac.jp/assets/2027年度春入学%20修士課程%20教員リスト_1.pdf`
- Guidelines index page (JP): `https://www.shibaura-it.ac.jp/examinee/graduate/guideline.html`
- Guidelines index page (EN): `https://www.shibaura-it.ac.jp/en/study/graduate/guideline.html`