---
name: 2slides
description: AI-powered presentation generation using 2slides API and MCP. Create slides from text content, match reference image styles, summarize documents into presentations, add voice narration, and look up how real published decks structure each slide (Slide References) so generated decks do not look like generic AI slides. Use when users request to "create a presentation", "make slides", "generate a deck", "create slides from this content/document/image", "make it look less like AI", "show me how real decks lay out X", or any presentation creation task. Supports theme selection, multiple languages, and both synchronous and asynchronous generation modes.
---

# 2slides Presentation Generation

Generate professional presentations using the 2slides AI API. Supports content-based generation, style matching from reference images, document summarization, voice narration, and Slide References: 20,000+ real slides from 500+ published decks, labelled by slide type, narrative role and layout, to plan and lay out a deck before generating it.

## Setup Requirements

Users must have a 2slides API key and credits:

1. **Get API Key:** Visit https://2slides.com/api to create an account and API key
   - New users receive **500 free credits** (~50 Fast PPT pages)
2. **Get more credits (Optional):** Visit https://2slides.com/pricing
   - **Pro subscription:** $12.50/month, or $132/year ($11.00/month), with 10,000 credits every month. Includes Slide References.
   - **Credit packages:** one-time purchase, credits never expire, up to 20% off on larger packages
3. **Set API Key:** Store the key in environment variable: `SLIDES_2SLIDES_API_KEY`

```bash
export SLIDES_2SLIDES_API_KEY="your_api_key_here"
```

**Credit Costs:**
- Fast PPT: 10 credits/page
- Nano Banana 1K/2K: 100 credits/page
- Nano Banana 4K: 200 credits/page
- Voice Narration: 210 credits/page
- Download Export: FREE
- Theme Search, Job Status: FREE
- Slide References: Pro subscription only, 0 credits

See [references/pricing.md](references/pricing.md) for detailed pricing information.

## Workflow Decision Tree

Choose the appropriate approach based on the user's request:

```
User Request
│
├─ "Create slides from this content/text"
│  └─> Use Content-Based Generation (Section 1)
│
├─ "Create slides like this image"
│  └─> Use Reference Image Generation (Section 2)
│
├─ "Create custom designed slides" or "Create PDF slides"
│  └─> Use Custom PDF Generation (Section 3)
│
├─ "Create slides from this document"
│  └─> Use Document Summarization (Section 4)
│
├─ "Add voice narration" or "Generate audio for slides"
│  └─> Use Voice Narration (Section 5)
│
├─ "Download slides as images" or "Export slides and voices"
│  └─> Use Download Export (Section 6)
│
├─ "Search for themes" or "What themes are available?"
│  └─> Use Theme Search (Section 7)
│
└─ "Make it look less like AI", "How do real decks show X?",
   "Plan this deck like a real earnings / investor / research deck"
   └─> Use Slide References (Section 8), then generate with Section 1-4
```

---

## 1. Content-Based Generation

Generate slides from user-provided text content.

### When to Use
- User provides content directly in their message
- User says "create a presentation about X"
- User provides structured outline or bullet points

### Workflow

**Step 1: Prepare Content**

Structure the content clearly for best results:

```
Title: [Main Topic]

Section 1: [Subtopic]
- Key point 1
- Key point 2
- Key point 3

Section 2: [Subtopic]
- Key point 1
- Key point 2
```

**Step 2: Choose Theme (Required)**

Search for an appropriate theme (themeId is required):

```bash
python scripts/search_themes.py --query "business"
python scripts/search_themes.py --query "professional"
python scripts/search_themes.py --query "creative"
```

Pick a theme ID from the results.

**Step 3: Generate Slides**

Use the `generate_slides.py` script with the theme ID:

```bash
# Basic generation (theme ID required)
python scripts/generate_slides.py --content "Your content here" --theme-id "theme123"

# In different language
python scripts/generate_slides.py --content "Your content" --theme-id "theme123" --language "Spanish"

# Async mode for longer presentations
python scripts/generate_slides.py --content "Your content" --theme-id "theme123" --mode async
```

**Step 4: Handle Results**

**Sync mode response:**
```json
{
  "slideUrl": "https://2slides.com/slides/abc123",
  "pdfUrl": "https://2slides.com/slides/abc123/download",
  "status": "completed"
}
```

Provide both URLs to the user:
- `slideUrl`: Interactive online slides
- `pdfUrl`: Downloadable PDF version

**Async mode response:**
```json
{
  "jobId": "job123",
  "status": "pending"
}
```

Poll for results:
```bash
python scripts/get_job_status.py --job-id "job123"
```

---

## 2. Reference Image Generation

Generate slides that match the style of a reference image.

### When to Use
- User provides an image URL and says "create slides like this"
- User wants to match existing brand/design style
- User has a template image they want to emulate

### Workflow

**Step 1: Verify Image URL**

Ensure the reference image is:
- Publicly accessible URL
- Valid image format (PNG, JPG, etc.)
- Represents the desired slide style

**Step 2: Generate Slides**

Use the `generate_slides.py` script with `--reference-image`:

```bash
python scripts/generate_slides.py \
  --content "Your presentation content" \
  --reference-image "https://example.com/template.jpg" \
  --language "Auto"
```

**Optional parameters (all values from [2slides API](https://2slides.com/api.md)):**
```bash
--language LANG                 # Auto, English, Spanish, Arabic, Portuguese, Indonesian,
                                 # Japanese, Russian, Hindi, French, German, Greek, Vietnamese,
                                 # Turkish, Polish, Italian, Korean, Simplified Chinese,
                                 # Traditional Chinese, Thai (default: Auto)
--mode sync|async                # default: sync for theme, async for reference-image
--aspect-ratio RATIO             # 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 (default: 16:9)
--resolution 1K|2K|4K            # default: 2K
--page N                         # 0=auto, 1-100 (default: 1)
--content-detail concise|standard # default: standard
```

**Note:** This uses Nano Banana Pro mode with credit costs:
- 1K/2K: 100 credits per page
- 4K: 200 credits per page

**Step 3: Handle Results**

This mode always runs synchronously and returns:
```json
{
  "slideUrl": "https://2slides.com/workspace?jobId=...",
  "pdfUrl": "https://...pdf...",
  "status": "completed",
  "message": "Successfully generated N slides",
  "slidePageCount": N
}
```

Provide both URLs to the user:
- `slideUrl`: View slides in 2slides workspace
- `pdfUrl`: Direct PDF download (expires in 1 hour)

**Processing time:** ~30 seconds per page (30-60 seconds typical for 1-2 pages)

---

## 3. Custom PDF Generation

Generate custom-designed slides from text without needing a reference image.

### When to Use
- User wants custom design without providing a reference image
- User requests "create PDF slides"
- User wants to specify design characteristics
- Alternative to theme-based generation with more design flexibility

### Workflow

**Step 1: Prepare Content**

Structure the content clearly:

```
Title: [Main Topic]

Section 1: [Subtopic]
- Key point 1
- Key point 2

Section 2: [Subtopic]
- Key point 1
- Key point 2
```

**Step 2: Generate Slides**

Use the `create_pdf_slides.py` script:

```bash
# Basic generation
python scripts/create_pdf_slides.py --content "Your content here"

# With design style (API: designStyle)
python scripts/create_pdf_slides.py \
  --content "Sales Report Q4 2025" \
  --design-style "modern minimalist, blue color scheme"

# High resolution with auto page detection
python scripts/create_pdf_slides.py \
  --content "Marketing Plan" \
  --resolution 4K \
  --page 0 \
  --content-detail standard
```

**Optional parameters:**
```bash
--design-style "text"           # Design instructions (API: designStyle)
--language LANG                 # Same as generate_slides (default: Auto)
--aspect-ratio RATIO           # 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 (default: 16:9)
--resolution 1K|2K|4K          # default: 2K
--page N                        # 0=auto, 1-100 (default: 1)
--content-detail concise|standard # default: standard
--mode sync|async               # default: async
```

**Step 3: Handle Results**

Returns same structure as create-like-this:
```json
{
  "slideUrl": "https://2slides.com/workspace?jobId=...",
  "pdfUrl": "https://...pdf...",
  "status": "completed",
  "message": "Successfully generated N slides",
  "slidePageCount": N
}
```

**Notes:**
- Same credit costs as create-like-this (100 credits/page for 1K/2K, 200 for 4K)
- Processing time: ~30 seconds per page
- Automatically generates PDF
- Uses AI to create custom design based on content and specs

---

## 4. Document Summarization

Generate slides from document content.

### When to Use
- User uploads a document (PDF, DOCX, TXT, etc.)
- User says "create slides from this document"
- User wants to summarize long content into presentation format

### Workflow

**Step 1: Read Document**

Use appropriate tool to read the document content:
- PDF: Use PDF reading tools
- DOCX: Use DOCX reading tools
- TXT/MD: Use Read tool

**Step 2: Extract Key Points**

Analyze the document and extract:
- Main topics and themes
- Key points for each section
- Important data, quotes, or examples
- Logical flow and structure

**Step 3: Structure Content**

Format extracted information into presentation structure:

```
Title: [Document Main Topic]

Introduction
- Context
- Purpose
- Overview

[Section 1 from document]
- Key point 1
- Key point 2
- Supporting detail

[Section 2 from document]
- Key point 1
- Key point 2
- Supporting detail

Conclusion
- Summary
- Key takeaways
- Next steps
```

**Step 4: Generate Slides**

Use content-based generation workflow (Section 1). First search for a theme, then generate:

```bash
# Search for appropriate theme
python scripts/search_themes.py --query "business"

# Generate with theme ID
python scripts/generate_slides.py --content "[Structured content from step 3]" --theme-id "theme123"
```

**Tips:**
- Keep slides concise (3-5 points per slide)
- Focus on key insights, not full text
- Use document headings as slide titles
- Include important statistics or quotes
- Ask user if they want specific sections highlighted

---

## 5. Voice Narration

Add AI-generated voice narration to slides.

### When to Use
- User wants to add audio to slides
- User requests "add voice narration" or "generate audio"
- User wants presentations with spoken content
- User needs multi-speaker narration

### Prerequisites

**IMPORTANT:** The slide generation job must be completed before adding narration.

1. Generate slides first using any method (Section 1, 2, 3, or 4)
2. Get the job ID from the generation result
3. Ensure job status is "completed" before requesting narration

### Workflow

**Step 1: Choose Voice**

30 voices available including:
- Puck (default)
- Aoede
- Charon
- Kore
- Fenrir
- Zephyr
- And 24 more...

List all voices:
```bash
python scripts/generate_narration.py --list-voices
```

**Step 2: Generate Narration**

Use the `generate_narration.py` script with the job ID:

```bash
# Basic narration with default voice
python scripts/generate_narration.py --job-id "abc-123-def-456"

# Single speaker, specific voice
python scripts/generate_narration.py --job-id "abc-123-def-456" --voice Aoede

# No speaker intro
python scripts/generate_narration.py --job-id "abc-123-def-456" --no-intro

# Multi-speaker (names required)
python scripts/generate_narration.py --job-id "abc-123-def-456" --multi-speaker \
  --speaker1-name "Alice" --speaker2-name "Bob" \
  --speaker1-voice Aoede --speaker2-voice Puck
```

**Parameters (aligned with [2slides API](https://2slides.com/api.md)):**
- `--job-id`: Job ID (required, UUID for Nano Banana)
- `--mode`: `single` or `multi` (default: single)
- `--speaker-name`: Speaker name (single mode)
- `--voice`: Voice name (default: Puck); use `--list-voices` for all 30
- `--content-mode`: `concise` or `standard` (default: standard)
- `--no-intro`: Omit speaker introduction (single mode)
- `--speaker1-name`, `--speaker2-name`: Required for multi mode
- `--speaker1-voice`, `--speaker2-voice`: Optional for multi mode
- `--multi-speaker`: Shortcut for `--mode multi`

**Step 3: Check Status**

Narration generation runs asynchronously:

```bash
python scripts/get_job_status.py --job-id "abc-123-def-456"
```

**Step 4: Handle Results**

Once completed, the job will include narration files. Use download endpoint (Section 6) to get audio files.

**Notes:**
- **Cost:** 210 credits per page (10 for text, 200 for audio)
- Processing time varies by slide count
- 30 voice options available
- Narration follows the language of the slides
- Multi-speaker mode uses different voices for variety

---

## 6. Download Export

Download slides as PNG images and voice narrations as WAV files.

### When to Use
- User wants to download slides as images
- User needs voice files separately
- User wants transcripts
- User needs slides in image format for other tools

### Workflow

**Step 1: Verify Job Complete**

Ensure slides (and optionally narration) are generated and job is completed.

**Step 2: Download Archive**

Use the `download_slides_pages_voices.py` script:

```bash
# Download with default filename (<job_id>.zip)
python scripts/download_slides_pages_voices.py --job-id "abc-123-def-456"

# Download to specific path
python scripts/download_slides_pages_voices.py \
  --job-id "abc-123-def-456" \
  --output "my-presentation.zip"
```

**Step 3: Extract Contents**

The ZIP archive contains:
- **Pages:** PNG files for each slide
- **Voices:** WAV audio files (if narration was generated)
- **Transcripts:** Text transcripts of narration

**Notes:**
- **Cost:** Completely FREE (no credits used)
- Download URLs valid for **1 hour only**
- Includes all pages and voice files
- High quality PNG export
- WAV format for audio

---

## 7. Theme Search

Find appropriate themes for presentations.

### When to Use
- Before generating slides with specific styling
- User asks "what themes are available?"
- User wants professional or branded appearance

### Workflow

**Search themes:**

```bash
# Search for specific style (query is required)
python scripts/search_themes.py --query "business"
python scripts/search_themes.py --query "creative"
python scripts/search_themes.py --query "education"
python scripts/search_themes.py --query "professional"

# Get more results
python scripts/search_themes.py --query "modern" --limit 50
```

**Theme selection:**

1. Show user available themes with names and descriptions
2. Ask user to choose or let them use default
3. Use the theme ID in generation request

---

## 8. Slide References (Pro subscription)

Look up how real, published decks structure the same kind of slide before generating, so AI-made decks stop looking generic ("unslop" the deck). The library holds 20,000+ slides from 500+ published decks (earnings results, investor days, research and consulting reports). Every slide is labelled with slide type, narrative role, layout pattern and chart types, checked by two models and reviewed by eye.

**Access:** requires an active 2Slides **Pro subscription** (monthly or yearly). Subscribers are charged **0 credits**. Without one, the API returns `403` with `code: "SUBSCRIPTION_REQUIRED"` and `upgradeUrl`, and the MCP tools return an error with the same message. Tell the user to subscribe at https://2slides.com/pricing, then retry with the same API key. Overview: https://2slides.com/slide-references

### When to Use
- User wants a deck that looks like a real company or analyst deck, not "AI slides"
- Before generating a hard slide type: KPI cards, revenue bridge, guidance, financial table, roadmap
- Planning the section order of an earnings, investor day, research or strategy deck

### Workflow

1. **Find reference slides** for the slide you are about to make:

```bash
python scripts/slide_references.py search --slide-type waterfall_bridge --deck-type earnings_results
python scripts/slide_references.py search --query "revenue bridge" --limit 5
python scripts/slide_references.py search --slide-type kpi_cards --narrative-role results --json
```

2. **Plan the deck from a real one** (sections with page ranges, slide type per page):

```bash
python scripts/slide_references.py deck rolls-royce-full-year-results-2024-ppt
```

3. **Open one slide in detail** (layout description, key visual elements, PPTX layout spec with element boxes, font sizes, type scale and palette):

```bash
python scripts/slide_references.py slide rolls-royce-full-year-results-2024-ppt 9
python scripts/slide_references.py slide rolls-royce-full-year-results-2024-ppt 9 --save-image ref.webp
```

4. **Generate** with Section 1-4, passing what you learned as structure: the section order, one idea per slide, the chart form and layout pattern, the type scale. With Nano Banana, describe the reference's layout in `create_pdf_slides.py --design-style`, or pass its `previewImageUrl` to `generate_slides.py --reference-image` to match its look.

**Filters (all optional):**
- `--slide-type`: 33 types, e.g. cover, agenda, kpi_cards, hero_stat, trend_chart, comparison_chart, waterfall_bridge, mix_breakdown, financial_table, guidance_outlook, timeline_roadmap, process_flow, case_study (an invalid value returns the full list)
- `--narrative-role`: opening, overview, results, drivers, strategy, outlook, evidence, governance_risk, appendix, closing
- `--deck-type`: earnings_results, investor_day_strategy, research_report, company_overview, sustainability_esg, consulting_thought_leadership, product_pitch
- `--chart-type`: bar, line, waterfall, pie_donut, table, map, ...
- `--layout-pattern`: title_single_visual, two_column, three_column, grid_4plus, sidebar_main, ...
- `--query`: free text matched against captions, titles, layouts and deck names
- `--limit`: 1-20 (default 8); at most two slides per deck are returned

**Rules:**
- Use references for **structure and layout only**. Write the user's own content; never copy text, numbers or logos from a reference deck.
- Rate limit: 60 requests per minute, shared by the three endpoints.

---

## Using the MCP Server

If the 2slides MCP server is configured in Claude Desktop, use the integrated tools instead of scripts.

**Two Configuration Modes:**

1. **Streamable HTTP Protocol (Recommended)**
   - Simplest setup, no local installation
   - Endpoint: `https://2slides.com/api/mcp?apikey=YOUR_2SLIDES_API_KEY`
   - Claude Code: `claude mcp add --transport http 2slides "https://2slides.com/api/mcp?apikey=YOUR_2SLIDES_API_KEY"`
   - JSON config: `"type": "http", "url": "https://2slides.com/api/mcp?apikey=YOUR_2SLIDES_API_KEY"`

2. **NPM Package (stdio)**
   - Runs a local process; needs Node.js 18+
   - Same 10 tools from version 0.3.0 (`2slides-mcp@latest`)
   - Claude Code: `claude mcp add 2slides -e API_KEY=YOUR_2SLIDES_API_KEY -- npx -y 2slides-mcp@latest`
   - JSON config: `"command": "npx", "args": ["-y", "2slides-mcp@latest"], "env": { "API_KEY": "YOUR_2SLIDES_API_KEY" }`

**Available MCP tools (10):**

| Tool | What it does | Cost |
|------|--------------|------|
| `slides_generate` | Fast PPT: generate a .pptx from a pre-built theme | 10 credits/page |
| `slides_create_pdf_slides` | Nano Banana: image-designed slides from text | 100 (1K/2K) or 200 (4K) credits/page |
| `slides_create_like_this` | Nano Banana: match the style of a reference image | 100 (1K/2K) or 200 (4K) credits/page |
| `slides_generate_narration` | Add AI voice narration to a Nano Banana job | 210 credits/page |
| `slides_download_slides_pages_voices` | Export pages + audio as a ZIP | Free |
| `themes_search` | Search themes (returns a `themeId`) | Free |
| `jobs_get` | Poll an async job to completion | Free |
| `slide_references_search` | Search real reviewed slides by slide type, role, deck type, chart, layout or text | Pro subscription, 0 credits |
| `deck_structure_get` | Sections and per-page slide types of one reference deck | Pro subscription, 0 credits |
| `slide_reference_get` | One reference slide: labels, layout spec and the slide image | Pro subscription, 0 credits |

See [mcp-integration.md](references/mcp-integration.md) for complete setup instructions and detailed tool documentation.

**When to use MCP vs scripts:**
- **Use MCP** in Claude Desktop when configured
- **Use scripts** in Claude Code CLI or when MCP not available

---

## Advanced Features

### Sync vs Async Mode

**Sync Mode (default):**
- Waits for generation to complete (30-60 seconds)
- Returns results immediately
- Best for quick presentations

**Async Mode:**
- Returns job ID immediately
- Poll for results with `get_job_status.py`
- Best for large presentations or batch processing
- **Recommended polling:** Check every 20-30 seconds to avoid server strain

### Rate Limits

Per API key, per minute:

- **Slide generation** (generate, create-like-this, create-pdf-slides, generate-narration, download-slides-pages-voices): 6
- **Theme search:** 6
- **Job status:** 10
- **Slide References** (search, deck, slide; shared): 60

If rate limited, wait before retrying or check plan limits.

### Credit Costs

- **Fast PPT (generate endpoint):** 10 credits per page
- **Nano Banana 1K/2K (create-like-this, create-pdf-slides):** 100 credits per page
- **Nano Banana 4K:** 200 credits per page
- **Voice Narration:** 210 credits per page (10 for text, 200 for audio)
- **Download Export:** FREE (no credits)
- **Theme Search, Job Status:** FREE
- **Slide References:** Pro subscription only, 0 credits

### Pro Subscription and Credits

**Pro subscription** (https://2slides.com/pricing):
- Pro Monthly: $12.50/month; Pro Yearly: $132/year ($11.00/month)
- 10,000 credits every month (~1,000 Fast PPT pages or ~100 Nano Banana pages), used before purchased credits; unused subscription credits do not roll over
- Includes Slide References (MCP and API) at 0 credits

**Credit Packages** (one-time purchase): (Current promotion: up to 20% off)
- 2,000 credits: $5.00
- 4,000 credits: $9.50 (5% off)
- 10,000 credits: $22.50 (10% off)
- 20,000 credits: $42.50 (15% off)
- 40,000 credits: $80.00 (20% off)

**New users receive 500 free credits** for onboarding (~50 Fast PPT pages).

**Credits never expire** - use them at your own pace.

**Purchase credits at:** https://2slides.com/pricing

### Download URL Expiration

All download URLs (PDF, ZIP archives) are valid for **1 hour only**. Download files promptly after generation.

### Language Support

Generate slides in multiple languages (use full language name):

```bash
--language "Auto"                # Automatic detection (default)
--language "English"             # English
--language "Simplified Chinese"  # 简体中文
--language "Traditional Chinese" # 繁體中文
--language "Spanish"             # Español
--language "French"              # Français
--language "German"              # Deutsch
--language "Japanese"            # 日本語
--language "Korean"              # 한국어
```

And more: Arabic, Portuguese, Indonesian, Russian, Hindi, Vietnamese, Turkish, Polish, Italian

### Error Handling

**Common error codes:**

1. **Missing API key**
   ```
   Error: API key not found
   Solution: Set SLIDES_2SLIDES_API_KEY environment variable
   ```

2. **RATE_LIMIT_EXCEEDED**
   ```
   Error: 429 Too Many Requests
   Solution: Wait 20-30 seconds before retrying
   Rate limits: slide generation 6/min, Slide References 60/min
   ```

3. **INSUFFICIENT_CREDITS**
   ```
   Error: Not enough credits
   Solution: Add credits at https://2slides.com/api
   ```

4. **SUBSCRIPTION_REQUIRED** (Slide References only)
   ```
   Error: 403, code SUBSCRIPTION_REQUIRED
   Solution: Slide References needs an active 2Slides Pro subscription.
   Ask the user to subscribe at https://2slides.com/pricing, then retry with the same key.
   The script exits with code 2 in this case.
   ```

5. **INVALID_JOB_ID**
   ```
   Error: Job ID not found or invalid
   Solution: Verify job ID format (must be UUID for Nano Banana)
   ```

6. **Invalid content**
   ```
   Error: 400 Bad Request
   Solution: Verify content format and parameters
   ```

---

## Script Parameter Reference (2slides API)

All scripts accept parameters that match [2slides API](https://2slides.com/api.md). Allowed values are defined in `scripts/api_constants.py` and enforced where applicable.

| Script | Key parameters | Allowed values (see script `--help` or api_constants.py) |
|--------|----------------|----------------------------------------------------------|
| `generate_slides.py` | `--language` | Auto, English, Spanish, Arabic, Portuguese, Indonesian, Japanese, Russian, Hindi, French, German, Greek, Vietnamese, Turkish, Polish, Italian, Korean, Simplified Chinese, Traditional Chinese, Thai |
| | `--mode` | sync, async |
| | `--aspect-ratio` | 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 |
| | `--resolution` | 1K, 2K, 4K |
| | `--content-detail` | concise, standard |
| `create_pdf_slides.py` | Same as above + `--design-style` (free text), `--mode` (default async) | |
| `generate_narration.py` | `--mode` | single, multi |
| | `--voice` | 30 voices (Puck, Aoede, Charon, …); use `--list-voices` |
| | `--content-mode` | concise, standard |
| | Multi: `--speaker1-name`, `--speaker2-name`, `--speaker1-voice`, `--speaker2-voice` | |
| `search_themes.py` | `--query` (required), `--limit` (1–100) | |
| `get_job_status.py` | `--job-id` (required) | |
| `download_slides_pages_voices.py` | `--job-id` (required), `--output` (path) | |
| `slide_references.py search` | `--slide-type`, `--narrative-role`, `--deck-type`, `--chart-type`, `--layout-pattern`, `--query`, `--limit` (1–20), `--json` | Roles and deck types in api_constants.py |
| `slide_references.py deck` | `slug` (from a search result) | |
| `slide_references.py slide` | `slug`, `page`, `--save-image PATH` | |

---

## Additional Documentation

### API Reference
See [api-reference.md](references/api-reference.md) for:
- All endpoints and parameters
- Request/response formats
- Authentication details
- Rate limits and best practices
- Error codes and handling

### Pricing Information
See [pricing.md](references/pricing.md) for:
- Credit packages and pricing
- Cost examples and calculations
- Free trial details
- Refund policy
- Enterprise options

---

## Tips for Best Results

**Avoiding the "AI slide" look:**
- Before a data-heavy or high-stakes deck, check 2-3 Slide References for the hardest slides (KPI cards, bridges, guidance, financial tables)
- Copy the structure, not the words: section order, one message per slide, an action title, the chart form a real analyst would use

**Content Structure:**
- Use clear headings and subheadings
- Keep bullet points concise
- Limit to 3-5 points per section
- Include relevant examples or data

**Theme Selection:**
- Theme ID is required for standard generation
- Search with keywords matching presentation purpose
- Common searches: "business", "professional", "creative", "education", "modern"
- Each theme has unique styling and layout

**Reference Images:**
- Use high-quality images for best results
- Can use URL or base64 encoded image
- Public URL must be accessible
- Consider resolution setting (1K/2K/4K) based on quality needs
- Use page=0 for automatic slide count detection

**Document Processing:**
- Extract only key information
- Don't try to fit entire document in slides
- Focus on main insights and takeaways
- Ask user which sections to emphasize
