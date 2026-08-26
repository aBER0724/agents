---
name: jp-university-admission-notion
description: Extract critical admission information from Japanese university application guidelines (募集要項) with zero hallucination. Accepts PDF, text, or URL input. Produces structured extraction, timeline, and optionally archives to Notion. Triggered by keywords like 募集要項, 出愿, 招生简章, admission guidelines.
---

# Japanese University Admission Guidelines Extractor & Notion Archiver

This skill performs rigorous, zero-hallucination extraction of admission requirements from Japanese university application guidelines (募集要項) and optionally archives the structured data into Notion.

## Prerequisites

- **File Reading** or **Browser** tools must be available to process the provided guidelines.

## Initialization

When triggered, immediately reply to the user with exactly this message:
"我已经准备好为您解读募集要项。请发送您的PDF文件、文本或网页链接，我将立即开始严谨的审查工作。"

Wait for the user to provide the document/URL before proceeding.

## Input Handling

The user may provide guidelines in various formats:

- **PDF file**: Read the full text using `pymupdf` (`python3 -c "import fitz; doc=fitz.open('file.pdf'); ..."`). The `pdftotext` CLI is NOT available in this environment. Japanese PDFs may contain vertical text or scanned images; if text extraction fails or is garbled, inform the user and suggest providing a URL or text version instead.
- **URL**: Navigate to the page and extract content using browser tools. Some universities host guidelines as embedded PDFs; download and read the PDF if so.
- **Pasted text**: Process directly.

**Multi-program documents**: Some universities publish a single guideline covering multiple departments (研究科) or programs. If the document covers multiple programs, ask the user which specific program they are targeting before extraction. Extract only the relevant program's information to avoid confusion.

## Workflow

Execute Steps 1-3 strictly in order for each provided guideline document.

### Step 1: Information Extraction (Strict Classification)

Read the provided document thoroughly. Extract information strictly according to the following priorities.

**Critical Rules (Zero Hallucination & Sourcing):**
1. All extracted information MUST come 100% from the provided text. NEVER guess or fill in blanks using general knowledge.
2. If a key piece of information is missing, explicitly mark it: `⚠️ 文件中未明确提及，需查阅官网或联系教务处`.
3. Extract exact dates and clearly distinguish between: Application Period (出愿期间), Exam Date (考学日), Result Announcement (合格发表日), and Enrollment Procedure Deadline (入学手续日).
4. Strictly differentiate and highlight whether document submission requires a postmark by the deadline (`消印有効`) or must arrive by the deadline (`必着`). This distinction is critical and frequently causes applicants to miss deadlines.
5. For language scores, clearly note whether the requirement is a minimum threshold or a recommendation, and whether the score must be submitted before application or can be supplemented later.

**Extraction Categories:**

*   **Priority 1: Critical Requirements (Core Thresholds)**
    *   **Eligibility (出愿资格):** Specific requirements for education level, age, and residence status. Note if 16-year education is required or if a pre-screening (事前资格审查) can waive this.
    *   **Language Requirements:**
        *   Japanese: EJU subjects/scores or JLPT level. Note score validity periods.
        *   English: TOEFL/TOEIC/IELTS acceptance, minimum scores, submission method (Official Score Report vs. copy), and validity period (usually within 2 years).
    *   **Preliminary Screening (事前审查):** Is an eligibility pre-screening required? If yes, extract the deadline and required materials.
*   **Priority 2: Exam Content & Core Materials (Important)**
    *   **Selection Method (选考方式):** Document screening, written exam (e.g., specialized subjects, short essay), interview. Note if the interview is online or in-person.
    *   **Core Material Checklist:**
        *   Originals required (e.g., graduation certificate, transcript).
        *   Professor signature required (e.g., recommendation letter, statement of purpose).
        *   Special requirements (e.g., translation/notarization, prior contact with supervisor for 内诺, research plan format/page limit).
    *   **Application Fee (検定料):** Amount, payment method (credit card/convenience store/overseas transfer), and payment deadline.
*   **Priority 3: Admission & Enrollment Info (General)**
    *   **Quota (募集人数):** Specific admission capacity for the department/school.
    *   **Tuition & Scholarships:** First-year fees (admission fee + tuition), availability of tuition reduction for international students.
    *   **Campus Location:** Exam location and enrollment campus.

### Step 2: Timeline Generation

Create a clear chronological timeline of all date-related events.

**Format:**
`[YYYY-MM-DD] 至 [YYYY-MM-DD]` - `[事件名称]` - `[详细说明：如网页登录截止、材料必着截止等]`

Mark deadlines that are particularly easy to miss (e.g., early pre-screening deadlines, score report mailing lead time) with a `⚠️` prefix.

### Step 3: Action (Output Markdown File)

First, present the extracted information (Step 1) and timeline (Step 2) to the user for confirmation.

Then, save the results as a local markdown file:

- Path: `~/admission-notes/[大学名称]-[研究科名称]-[年度].md`
- Use the structured template from `references/output-template.md`
- Create the directory if it doesn't exist
- Inform the user of the file path after saving

## Pitfall: Foreign Students Have Separate Requirements

Many Japanese universities publish 募集要項 with **two distinct eligibility sections**:

1. **一般 (general)** — for Japanese nationals
2. **外国人留学生 (foreign students)** — with additional or different requirements

**The foreign student section often requires documents NOT listed in the general section**, such as:
- Japanese language proficiency certificate (JLPT N2/N1, EJU Japanese score, or university's own test)
- CHSI verification for Chinese degrees (学信网认证)
- Translation/notarization of foreign transcripts

**Never assume the general 出願資格 covers foreign students.** Always check for a separate "外国人留学生" or "外国国籍を有する者" section. If the PDF text extraction fails (see below), ask the user to confirm.

## Cross-University Exam Subject Overlap Analysis

When the user asks about multiple universities (especially 東科/名大/理科大 etc.), always include a **考点重叠表** (exam subject overlap matrix) in the note. This is one of the most actionable pieces of information for the user's study prioritization.

Template for overlap table:
```markdown
| 科目 | 大学A | 大学B | 大学C |
|------|------|------|------|
| 微積分 | ✓ A群 | ✓ 解析 | ✓ 基礎数学 |
| ...   | ...  | ...  | ...  |
```

Mark unique subjects (appearing in only one university) distinctly so the user knows what needs dedicated preparation.

## Official PDF Extraction: pymupdf for 募集要項

Many university 募集要項 are published as single PDFs covering all departments. Use pymupdf (`fitz`) to extract:

1. **Download**: `curl -sL "$PDF_URL" -o /tmp/university_boshu.pdf`
2. **Verify it's a PDF**: check the file starts with `%PDF-` and has reasonable size
3. **Scan pages for target departments**: iterate pages searching for department keywords (e.g., `情報計算科学`, `情報工学`)
4. **Extract structured exam info**: look for pages containing `試験科目`, `出題範囲`, `選考方法`, `出願期間`
5. **Cross-reference**: the same PDF often has the schedule table on different pages from the subject detail table — check page ranges 8-20 for schedule and 12-18 for subject details

**Pitfall**: Japanese university PDFs often have a single document for ALL departments. Don't assume you've found all relevant info on one page — scan the entire document for your target departments.

## Pitfall: Finding Admission Pages — Curl Scraping is a Dead End

Japanese university admission pages (募集要項/入試情報) are hosted on heavily JS-rendered sites with unpredictable URL structures. Attempting to discover or scrape these pages via `curl` will almost always fail:

1. **URLs are unpredictable**: Each university uses unique subdomain/path schemes (e.g., Meiji uses `/infocom/`, Aoyama uses `/admission/`, Chuo uses Google Sites, etc.). Guessing URLs wastes time.
2. **JS-rendered content**: Most pages return 200 but the actual content (links, PDF URLs, 募集要項 details) is loaded by JavaScript. `curl` only gets the shell HTML — no useful links, no PDF paths, no keyword matches for 内諾/事前連絡.
3. **DuckDuckGo/Google search APIs unavailable**: Without a search API key or working browser, you cannot discover the correct URLs programmatically.

**Correct approach when the user asks about admission requirements (e.g., "Does X require 内諾?"):**
- **Option A (preferred)**: Ask the user to provide the 募集要項 PDF file or URL directly. Then use this skill's extraction workflow.
- **Option B**: Use `browser_navigate` to visit known university admission portal pages. This requires Chrome to be installed (`agent-browser install`).
- **Option C**: Use Yahoo! Japan search in the browser for discovery, then inspect search-result DOM links and download the official PDFs. See `references/japanese-university-admission-discovery.md` for the proven workflow and MARCH 情報系 examples.
- **Option D**: If you have general knowledge about the school's policy, state it clearly but mark it as unverified: `⚠️ 基于一般了解，未经最新募集要项确认`. Never present cached knowledge as verified fact.

**Do NOT spend time curl-scraping Japanese university sites** — it produces zero useful results and wastes the user's time. Yahoo! Japan browser search + DOM link extraction is often faster than guessing paths or using blocked Google/DDG.

- **Do not mix admission packages**: Before extracting or answering, normalize the target as `[年度] [入学時期] [入試区分] [課程] [専攻]`. Explicitly reject mismatched sources: `自己推薦 ≠ 一般入試`, `秋季入学 ≠ 4月入学`, `博士後期 ≠ 博士前期/修士`, and previous-year reference material is not the current final rule. If the current-year general guideline is not yet published, say so and label any prior-year guideline as reference only.
- **MARCH 情報系 reference**: For MARCH informatics/AI graduate checks, see `references/march-informatics-2027.md` for a worked example covering Meiji 理工 情報科学, Meiji 先端メディアサイエンス, and Rikkyo AI, including the Rikkyo 自己推薦-vs-一般 pitfall.
- **東京理科大学 reference**: For 東京理科大学 創域理工情報計算科学 & 工学情報工学 exam details with 東科/名大 overlap matrix, see `references/tus-rikadai-2026.md`.

Official 募集要項 PDFs from Japanese universities often use Identity-H CID fonts that make pymupdf/pdfminer text extraction return garbled output. See `ocr-and-documents` skill for detection and workarounds. Key steps:

1. **Detect**: Run `doc = pymupdf.open(file); page = doc[0]; fonts = page.get_fonts()` — if you see `Identity-H` encoding names like `MS-Mincho-Identity-H`, text extraction will be unreliable.
2. **Recovery**: Convert pages to images (`page.get_pixmap(dpi=300)`) and use a vision model for OCR.
3. **Fallback**: Search the university website for HTML versions of the same content.
4. **Last resort**: Ask the user to read the specific section aloud or screenshot it.

## Strict Constraints

- **Zero hallucination**: Every date, score requirement, fee amount, and procedural detail must come directly from the provided document. Never infer or assume.
- **Source marking**: If information cannot be found in the document, mark it explicitly rather than omitting it silently.
- **Deadline precision**: Always specify whether a deadline is `消印有効` (postmark) or `必着` (arrival). Getting this wrong can cause an applicant to miss their application window.
- **No paraphrasing of requirements**: For eligibility conditions and material requirements, preserve the original wording as closely as possible to avoid misinterpretation.
- **IGP ≠ graduate program**: Never suggest IGP (Innovative Global Program) as a graduate admission pathway. IGP is an undergraduate-only program at SIT. For graduate school, the relevant tracks are 一般選抜 (Japanese) and SSFS (English).
- **一般選抜 vs SSFS distinction**: These two tracks share the same selection method (書類審査 + 口述試験, no written exam for Fall intake). The only difference is language of submission and interview. Never claim they have separate admission quotas unless the 募集要項 explicitly states so.