---
name: Woodkari Exports
description: Wooden and resin trays and boxes from Sambhal, shown on white and forest green and ordered on WhatsApp.
colors:
  forest-green: "#1d4a3a"
  forest-deep: "#143629"
  soft-gold: "#d6b877"
  brass: "#8a6a2c"
  paper: "#ffffff"
  stone: "#f2efe9"
  stone-deep: "#e8e4da"
  mist: "#eaf0ec"
  hairline: "#e2dfd6"
  ink: "#17201b"
  moss-soft: "#56605a"
  on-green-muted: "#cfdcd3"
typography:
  display:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "clamp(32px, 4.4vw, 52px)"
    fontWeight: 600
    lineHeight: 1.15
  headline:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "clamp(24px, 2.8vw, 34px)"
    fontWeight: 600
    lineHeight: 1.15
  title:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.35
  wordmark:
    fontFamily: "Instrument Serif, Iowan Old Style, Georgia, serif"
    fontSize: "36px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
  product-name:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "18px"
    fontWeight: 500
    lineHeight: 1.3
  price:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "18px"
    fontWeight: 600
    fontFeature: "tnum, lnum"
  button:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.005em"
  label:
    fontFamily: "Hanken Grotesk, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "12.5px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "0.02em"
rounded:
  tag: "2px"
  sm: "3px"
  round: "50%"
spacing:
  gutter: "18px"
  gutter-wide: "36px"
  section: "64px"
  section-wide: "96px"
  close: "88px"
  close-wide: "128px"
  container: "1280px"
components:
  button-primary:
    backgroundColor: "{colors.forest-green}"
    textColor: "{colors.paper}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: "12px 26px"
    height: "52px"
  button-primary-hover:
    backgroundColor: "{colors.forest-deep}"
    textColor: "{colors.paper}"
  button-line:
    textColor: "{colors.forest-green}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: "12px 26px"
    height: "52px"
  button-line-hover:
    backgroundColor: "{colors.forest-green}"
    textColor: "{colors.paper}"
  button-inverse:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.forest-green}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: "12px 26px"
    height: "52px"
  button-inverse-hover:
    backgroundColor: "{colors.soft-gold}"
    textColor: "{colors.forest-deep}"
  button-ghost:
    textColor: "{colors.paper}"
    typography: "{typography.button}"
    rounded: "{rounded.sm}"
    padding: "12px 26px"
    height: "52px"
  button-ghost-hover:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.forest-green}"
  header-whatsapp:
    backgroundColor: "{colors.forest-green}"
    textColor: "{colors.paper}"
    rounded: "{rounded.sm}"
    padding: "8px 18px"
    height: "44px"
  icon-button:
    textColor: "{colors.ink}"
    rounded: "{rounded.round}"
    size: "44px"
  icon-button-hover:
    backgroundColor: "{colors.mist}"
    textColor: "{colors.forest-green}"
  whatsapp-fab:
    backgroundColor: "{colors.forest-green}"
    textColor: "{colors.paper}"
    rounded: "{rounded.round}"
    size: "56px"
  picture-tag:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "5px 7px"
  product-photo:
    backgroundColor: "{colors.stone}"
    rounded: "{rounded.sm}"
  price-tag:
    textColor: "{colors.forest-green}"
    typography: "{typography.price}"
  band-green:
    backgroundColor: "{colors.forest-green}"
    textColor: "{colors.on-green-muted}"
    padding: "96px 0"
  band-stone:
    backgroundColor: "{colors.stone}"
    textColor: "{colors.ink}"
    padding: "96px 0"
  footer:
    backgroundColor: "{colors.forest-deep}"
    textColor: "{colors.on-green-muted}"
---

# Design System: Woodkari Exports

## Overview

A small workshop's catalogue. White pages, forest green on the things a buyer acts on and in the footer, one plain sans for headings and text, and pictures that stand still. Changed on 22 Dec 2026 because the owner found the site too AI-looking: the slideshow, the moving ribbon, scroll reveals, the giant footer name, the staged room pictures and the large condensed serif headings were taken out.

- Content is simply there. Nothing moves because the page was scrolled.
- Instrument Serif is the wordmark only.
- 3px corners, hairline rules, flat surfaces; circles only for icon buttons and the WhatsApp button.
- Every picture that is not a photo of a real piece is honest about it: a label on the product page, one line above each grid.

## Colors

A white-and-stone catalogue with one deep forest green and two metals used sparingly.

### Primary
- **Forest Green** (forest-green): the brand field. Desktop hero panel and the phone hero's text block, the bulk band, primary and header WhatsApp buttons, the floating WhatsApp button, every price, links, the active tab underline, the focus ring, text selection and the browser `theme-color`.
- **Forest Deep** (forest-deep): the footer ground and the hover state of primary buttons (wipes up from the bottom edge).

### Secondary
- **Soft Gold** (soft-gold): the warm accent on green only. Step numerals in the green band, the active slideshow progress bar on desktop, the price inside the slide name chip, footer column headings, footer link hover, and the inverse button's hover fill.
- **Brass** (brass): the metal on light grounds. Step numerals on white and stone, and the small rotated-square marks between ribbon phrases.

### Neutral
- **Paper** (paper): page ground, header, drawer, search sheet, sticky buy bar, inverse buttons, picture labels (at 94% opacity).
- **Stone** (stone): the greige band behind the workshop section and the ribbon, and the ground behind every product photo, so studio pictures with white backgrounds sit on one backdrop (photos multiply onto it).
- **Stone Deep** (stone-deep): the curtain that lifts off a product card's picture on reveal.
- **Mist** (mist): the round hover wash behind header icon buttons.
- **Hairline** (hairline): every rule: header and tab borders, list and FAQ dividers, fact rows, the sticky bar's top edge.
- **Ink** (ink): headings and body text on light grounds.
- **Moss Soft** (moss-soft): secondary text: short descriptions, fact labels, crumbs, FAQ answers, notes.
- **On-green Muted** (on-green-muted): body and step text inside the green band and the footer.

### Named Rules
**The Green Field Rule.** Forest green is laid down as a whole field or as the thing a buyer acts on. It is never a tint, a gradient wash or a decorative stripe; every price and every primary action is green, and nothing decorative is.

**The Gold-on-Green Rule.** Soft gold appears only on a green surface. On white or stone the same role goes to brass. A gold element on white is a defect.

## Typography

**Wordmark:** Instrument Serif 400, header and footer logo only.
**Headings and text:** Hanken Grotesk, self-hosted variable 400-700. Headings use one switch in `build/build.py`: `--head` and `--head-w`. A (current) is `var(--sans)` at 600. B is `var(--young)` (Young Serif) at 400.

- h1 `clamp(32px, 4.4vw, 52px)`, h2 `clamp(24px, 2.8vw, 34px)`, line height 1.15, no tight letter spacing.
- FAQ questions 17px sans 600. Product names sans 500. Prices sans 600, tabular figures, forest green.
- Body 17px / 1.6.

## Layout

Container max 1280px, gutter 18px (36px from 760px). Sections 64px apart on phones, 96px from 900px, all on white apart from the footer (the trade pages keep stone bands).

- **Home:** still workshop photo (above the text on a phone, right of it from 900px), six category tiles, eight pieces, bulk text with a two-column table, the workshop (paragraphs, then the clip with two photos stacked beside it), engraving, questions, contact, registered business.
- **Product grid:** 2 columns on phones, 3 from 760px, 4 from 900px on list pages.
- **Long lists:** designs.html shows the first 8 of each of the six site categories, category pages the first 24, then a "Show all N ..." button. All cards are in the HTML; without JavaScript all show.
- **Product page:** gallery and buy column from 960px; a fixed buy bar on phones. With no price it is one full-width "Ask the price on WhatsApp" button.
- **Footer:** shop links in two columns.

## Elevation & Depth

Flat. Depth comes from tonal grounds (white, stone, green, deep green), hairlines, and photos, not from shadows. Two elements cast a shadow, both because they float over content: the header once the page scrolls, and the floating WhatsApp button. Text on photos gets a soft shadow on the phone hero only.

### Shadow Vocabulary
- **Header lift** (`box-shadow: 0 1px 0 #e2dfd6, 0 10px 30px -22px rgba(20,54,41,.5)`): under the sticky header after the page scrolls.
- **Floating button** (`box-shadow: 0 0 0 1.5px rgba(255,255,255,.5), 0 10px 26px -6px rgba(12,40,28,.5)`): the WhatsApp button, with a thin white ring so it reads on green.
- **Hero text** (`text-shadow: 0 2px 22px rgba(10,26,19,.45)`): phone hero headline over the picture's edge.

### Named Rules
**The Flat Catalogue Rule.** Cards, photos, bands and buttons have no shadow. Only what floats over the page (sticky header, floating button) is lifted.

## Shapes

Nearly square. Buttons, photos, product cards, tiles and the header WhatsApp button share one small 3px radius; picture labels and the slide name chip are 2px. Circles are kept for 44px icon buttons (menu, search, close, pause) and the 56px WhatsApp button. Rules are 1px hairlines; the search field is underlined with a 1.5px ink rule; the active tab is a 2px green underline that grows from the left. Pill shapes are not used.

## Components

- **Buttons:** 3px corners, 52px high. Primary green, line (green ring). Hover changes colour on mouse pointers; press scales to 0.97. No arrows.
- **Product cards:** picture, name, design number, price or the "Get price on WhatsApp" button. No badge on the picture, no "made on order" line.
- **Picture labels:** product and design page galleries: "Design picture · made to order" or "Our piece, plain photo". Grids carry one line: "Pictures are design pictures. Your piece is made after you order."
- **Certificates:** two crops side by side, 1px hairline border, no shadow, tap to open.
- **Motion that stays:** hover and press states, the menu drawer and its panes, search sheet, gallery arrows and thumbnails, FAQ open, header tab row tucking, floating button hiding. All off under reduced motion.

## Do's and Don'ts

- Do put green on prices and main actions; soft gold only on green.
- Do keep arrows only where something moves (gallery, back, sub-menu).
- Don't add scroll reveals, auto slideshows, tickers, giant decorative text or text over photos.
- Don't set headings in Instrument Serif.
- Don't bring back navy with gold, or walnut brown, as the site palette.
- Don't add drop shadows to cards, photos or bands.
