#!/usr/bin/env python3
"""Builds the Woodkari shop (static HTML) into an output folder.

  python3 build/build.py v2        -> preview at /v2/ (noindex)
  python3 build/build.py .         -> live site at the root

Edit PRODUCTS, WHATSAPP and prices here, then rebuild. No other tooling.
Every fact below must be OWNER-said or READ from a source (agency-research ops/fact_check_14nov.md).
"""
import glob, html, json, os, re, sys, urllib.parse

OUT = sys.argv[1] if len(sys.argv) > 1 else "v2"
PREVIEW = OUT != "."
SITE = "https://woodkariexports.com"
BASE = SITE + ("" if OUT == "." else "/" + OUT)
UP = "" if OUT == "." else "../"  # assets live at the root; a preview folder points one level up

PIXEL_ID = "1148906040829800"  # Meta Pixel ID (owner approved 19 Nov); empty = no pixel code on any page
WHATSAPP = "916397121223"  # the only place the number is typed (audit F395)
WA_PRINTED = f"+{WHATSAPP[:2]} {WHATSAPP[2:7]} {WHATSAPP[7:]}"  # as printed on the pages
EMAIL = "sales@woodkariexports.com"
# Advance rule (owner D-448, 25 Nov): under ₹2,000 -> ₹200; ₹2,000 or more -> 50% (rounded up); or the full amount.
ADV_RULE = "Advance: an order under ₹2,000 starts with ₹200; an order of ₹2,000 or more with 50%. Or pay the full amount now. The balance is paid before dispatch."

# imgs: (file key, alt, caption). card: (studio key, in-use key) for the shop grid.
PRODUCTS = [
    dict(slug="navy-ivory-floral-tray", name="Navy & Ivory Floral Tray", cat="resin", price=1999, mto=True,
         title="Navy & Ivory Floral Resin Tray, Made to Order | Woodkari",
         desc="Ivory tray with a navy floral pattern filled in resin and a handle cut into each side. 14 × 8 inches. Made to order in India.",
         short="Resin · 14 × 8 in, cut-out handles", card=("navy-top", "navy-front"),
         lede="An ivory tray with a navy floral pattern filled in resin, and a handle cut into each side.",
         uses="Tea for two, or a tray for the dressing table.",
         facts=[("Size", "14 × 8 inches (36 × 20 cm), rim 2 inches high"), ("Top", "Pattern filled in resin"), ("Core", "MDF wood board"),
                ("Made in", "India")],
         imgs=[("navy-front", "Navy and ivory floral tray on a wooden table", "Made to order"),
               ("navy-use", "Navy and ivory floral tray carrying two cups of tea and biscuits", "Made to order"),
               ("navy-top", "Navy and ivory floral tray seen from above", "Made to order"),
               ("navy-white", "Navy and ivory floral tray on a plain white background", "Made to order"),
               ("navy-side", "Navy and ivory floral tray seen from the side on a wooden table", "Made to order"),
               ("navy-close", "Navy and ivory floral tray: close view of the floral pattern and a cut-out handle", "Made to order"),
               ("navy-hands", "Navy and ivory floral tray held in two hands", "Made to order"),
               ("navy-stack", "Five navy and ivory floral trays stacked, for bulk orders", "Made to order")]),
    dict(slug="black-white-floral-tray-set", name="Black & White Floral Tray Set", cat="resin", price=6999, unit="set of 2", mto=True,
         title="Black & White Floral Resin Tray Set, Made to Order | Woodkari",
         desc="A round and a rectangular tray with a black and white floral pattern in the look of bone inlay, filled in resin. Made to order in India.",
         short="Resin · one round, one rectangular", card=("bw-top", "bw-front"),
         lede="A round tray and a rectangular tray with a black and white floral pattern, in the look of bone inlay, filled in resin.",
         uses="A pair for the dining table or the living room.",
         facts=[("In the set", "1 round tray and 1 rectangular tray"), ("Size", "Rectangle 18 × 10 inches (46 × 25 cm). Round tray: size on request"), ("Top", "Pattern filled in resin"),
                ("Core", "MDF wood board"), ("Made in", "India")],
         imgs=[("bw-front", "Black and white floral tray set, one round and one rectangular tray, on a wooden table", "Made to order"),
               ("bw-use", "Black and white floral tray set with tea and snacks on a dining table", "Made to order"),
               ("bw-top", "Black and white floral tray set, the two trays side by side, seen from above", "Made to order"),
               ("bw-white", "Black and white floral tray set on a plain white background", "Made to order"),
               ("bw-side-round", "Round tray of the black and white floral tray set, seen from the side", "Made to order"),
               ("bw-close", "Black and white floral tray set: close view of the floral pattern", "Made to order")]),
    dict(slug="red-chevron-tray", name="Red Chevron Tray", cat="resin", price=2799, mto=True,
         title="Red Chevron Resin Tray, 16 × 10 in, Made to Order | Woodkari",
         desc="White-framed tray with a red and white chevron pattern filled in resin. 16 × 10 inches, rim 2 inches high. Made to order in India.",
         short="Resin · 16 × 10 in, red and white zigzag", card=("chevron-top", "chevron-front"),
         lede="A white-framed rectangular tray with a red and white chevron pattern filled in resin.",
         uses="Breakfast in bed, or a bright tray for the kitchen counter.",
         facts=[("Size", "16 × 10 inches (41 × 25 cm), rim 2 inches high"), ("Top", "Pattern filled in resin"), ("Core", "MDF wood board"),
                ("Made in", "India")],
         imgs=[("chevron-front", "Red chevron tray: white frame and a red and white chevron pattern, on a wooden table", "Made to order"),
               ("chevron-use", "Red chevron tray carrying a glass jug and two glasses of water", "Made to order"),
               ("chevron-top", "Red chevron tray seen from above", "Made to order"),
               ("chevron-side", "Red chevron tray seen from the side on a wooden table", "Made to order"),
               ("chevron-hands", "Red chevron tray held in two hands", "Made to order"),
               ("chevron-stack", "Five red chevron trays stacked, for bulk orders", "Made to order")]),
    dict(slug="gold-flake-resin-tray", name="Gold-flake Resin Tray", cat="resin", price=None, bulk_only=True, mto=True,
         title="Gold-flake Resin Tray, Bulk Orders from 25 | Woodkari",
         desc="Made all of resin, black with gold flakes and two gold-tone leaf handles. Made to order in India, for bulk orders only, from 25 pieces. Price on WhatsApp.",
         short="All resin · gold flakes, leaf handles", card=("gold-top", "gold-front"),
         lede="Made all of resin, black and marbled with gold flakes, with two gold-tone leaf handles. Made for bulk orders only, from 25 pieces.",
         uses="Serving trays for a hotel, a wedding or a company gift.",
         facts=[("Material", "All resin, no board inside"), ("Colour", "Black with gold flakes"), ("Handles", "Gold-tone leaves"),
                ("Size", "On request"), ("Made in", "India"), ("Orders", "Bulk only, from 25 pieces. Price on WhatsApp")],
         imgs=[("gold-front", "Gold-flake resin tray, black with gold flakes and leaf handles, on a wooden table", "Made to order"),
               ("gold-use", "Gold-flake resin tray holding two bowls of pistachios and almonds", "Made to order"),
               ("gold-top", "Gold-flake resin tray seen from above", "Made to order"),
               ("gold-white", "Gold-flake resin tray on a plain white background", "Made to order"),
               ("gold-side", "Gold-flake resin tray seen from the side on a wooden table", "Made to order"),
               ("gold-close", "Gold-flake resin tray: close view of the gold flakes and a leaf handle", "Made to order"),
               ("gold-stack", "Four gold-flake resin trays stacked, for bulk orders", "Made to order")]),
    dict(slug="fluted-box-tray", name="Fluted Box Tray", cat="wood", price=1299,
         title="Acacia Fluted Box Tray, Bulk from 25 | Woodkari, India",
         desc="Open box tray in acacia wood with fluted sides and a scalloped rim, finished by hand. 11.5 × 7 × 3 inches. Made in our workshop in India.",
         short="Acacia · 11.5 × 7 × 3 in", card=("fluted-real1", None),
         lede="An open box tray in acacia wood. The sides are cut into upright flutes and the rim is scalloped, then the piece is finished by hand to a warm walnut tone.",
         uses="Keys and wallet by the door, a dressing table, a desk, or a gift hamper.",
         facts=[("Size", "11.5 × 7 inches, 3 inches high (29 × 18 × 7.6 cm)"), ("Wood", "Acacia"), ("Finish", "Walnut-tone polish, finished by hand"),
                ("Made in", "Our workshop in India"),
                ("Goes with", "The Room Tray: same 11.5 inch side"),
                ("Other sizes", "Any size, on order"),
                ("Name or logo", "By laser, on 50 pieces or more of one design")],
         imgs=[("fluted-real1", "Fluted box tray, plain photo from the front", "Our piece, plain photo"),
               ("fluted-real2", "Fluted box tray, plain photo from the side", "Our piece, plain photo"),
               ("fluted-real3", "Fluted box tray, plain photo from above", "Our piece, plain photo"),
               ("fluted-front", "Fluted box tray on a wooden table, seen from the front", "Styled picture"),
               ("fluted-use", "Fluted box tray on the floor by a door, holding car keys and a wallet", "Styled picture"),
               ("fluted-top", "Fluted box tray seen from above on a white sheet", "Styled picture")]),
    dict(slug="room-tray", name="Room Tray", cat="wood", price=1799,
         title="Room Tray for Hotels, Acacia Wood, Bulk from 25 | Woodkari",
         desc="Acacia board with round dips and slots, and a four-box caddy: the tea tray of a hotel guest room. 15 × 11.5 inches. Made in our workshop in India.",
         short="Acacia · 15 × 11.5 in, with caddy", card=("room-real1", None),
         lede="A solid acacia board with one large round dip, two small ones and two long slots, and a four-box caddy that stands beside it. Made as the tea tray of a hotel guest room.",
         uses="Kettle and cups in a guest room, or watch, phone and keys on a bedside table.",
         facts=[("Size", "Tray 15 × 11.5 inches (38 × 29 cm). Caddy 10 inches long"), ("Wood", "Acacia"), ("Finish", "Walnut-tone polish, finished by hand"),
                ("Made in", "Our workshop in India"),
                ("Other sizes", "Any size, on order"),
                ("Name or logo", "A hotel name or logo by laser, on 50 pieces or more")],
         imgs=[("room-real1", "Room tray, plain photo from the front", "Our piece, plain photo"),
               ("room-real2", "Room tray, plain photo from the side", "Our piece, plain photo"),
               ("room-real3", "Room tray, plain photo, front view", "Our piece, plain photo"),
               ("room-front", "Room tray on a wooden table with two cups of tea", "Styled picture"),
               ("room-use", "Room tray on a bedside table with a kettle, keys and a phone", "Styled picture"),
               ("room-top", "Room tray seen from above on a white sheet", "Styled picture")])
]

# owner D-334 (22 Nov 18:20): Fluted Box Tray and Room Tray off the site for now ("abhi unki zaroorat nahi"); their data stays here, their URLs redirect to trays.html
# D-1051 (owner, 25 Dec: "Moq rakho"): no one-piece price and no one-box Pay button; the minimum is shown (D-644: a first order of 10 works).
SET_KEYS = {"black-white-floral-tray-set", "OW-25"}


def moq_line(name, key=""):
    u = "sets" if key in SET_KEYS or re.search(r"\b(?:sets?|pairs?)\b", name, re.I) else "pieces"
    return f"Minimum order: 25 {u} of one design. A first order of 10 {u} of one design works."


PRODUCTS_OFF = {"fluted-box-tray", "room-tray"}
PRODUCTS = [p for p in PRODUCTS if p["slug"] not in PRODUCTS_OFF]
for _p in PRODUCTS:  # D-1051: no one-piece price; these read like the bulk-only tray
    _p.update(price=None, bulk_only=True)

CATS = [("all", "Everything"), ("wood", "Mango wood"), ("resin", "Resin trays"), ("u1500", "Under ₹1,500")]

DESIGNS = [("d-coaster", "Resin coaster set"), ("d-tissue", "Resin tissue box"), ("d-roundbox", "Round box with resin lid"),
           ("d-board", "Serving board"), ("d-cutlery", "Cutlery and napkin stand"), ("d-trivet", "Resin trivets")]

# designs.html: 41 design pictures made from the owner's reference PDFs (D-204; owner 15 Nov: "A sab laga do" =
# on the site now as "Design picture, made on order", price on WhatsApp). (group id, code prefix, heading, line, [(file, name)])
MTO = [
    ("painted", "PT", "Painted trays and bowls", "Wooden trays, bowls and boards with a painted (meena) design.", [
        ("wooden-meena-tray-3", "Round tray, peacock feathers"), ("wooden-meena-tray-1", "Oval tray, teal paisley"),
        ("wooden-meena-tray-2", "Tray and bowl, marigold on teal"), ("wooden-meena-tray-4", "Tray with handles, marigold garland"),
        ("wooden-meena-tray-5", "Tray, bowl and servers, red hibiscus"), ("wooden-meena-tray-6", "Bowls and spoon, parrots and mangoes"),
        ("wooden-meena-tray-7", "Round tray and bowls, pink lotus"), ("wooden-meena-tray-8", "Board, bowl and servers, small flowers"),
        ("wooden-meena-tray-9", "Tray, Warli village scene")]),
    ("bath", "BS", "Resin bathroom sets", "Soap dispenser, tumbler, tray and more, in resin.", [
        ("resin-bathroom-set-1", "Bathroom set, ivory marble look"), ("resin-bathroom-set-2", "Bathroom set, green malachite look"),
        ("resin-bathroom-set-3", "Bathroom set, rose quartz look"), ("resin-bathroom-set-4", "Bathroom set, amber tortoiseshell look"),
        ("resin-bathroom-set-5", "Bathroom set, jade green"), ("resin-bathroom-set-6", "Bathroom set, cream onyx look"),
        ("resin-bathroom-set-7", "Bathroom set, coral marble look")]),
    ("bowls", "RB", "Resin bowls and platters", "Bowls, platters and salad servers in resin.", [
        ("resin-tableware-1", "Platter, bowl and servers, sky blue"), ("resin-tableware-2", "Platter, bowls and servers, emerald swirl"),
        ("resin-tableware-3", "Bowls, divided platter and servers, amber"), ("resin-tableware-4", "Bowls, cake stand and servers, cobalt blue"),
        ("resin-tableware-5", "Bowls and vase, teal"), ("resin-tableware-6", "Bowls, platter and servers, blue marble look")]),
    ("boards", "WB", "Wooden boards", "Chopping and serving boards, engraved by laser or with a resin pour.", [
        ("wooden-chopping-board-1", "Board, engraved sprig"), ("wooden-chopping-board-2", "Dark board, engraved flowers"),
        ("wooden-chopping-board-3", "Board with white resin pour and 2 spatulas"), ("wooden-chopping-board-4", "Board, engraved lotus"),
        ("wooden-chopping-board-5", "Board, engraved leaf branch"), ("wooden-chopping-board-6", "Slim board, engraved herb"),
        ("wooden-chopping-board-7", "Board with pink resin pour")]),
    ("candles", "CS", "Candle stands", "Wooden tealight holders and candle stands.", [
        ("wooden-candle-stand-1", "Hexagon tealight blocks, set of 7"), ("wooden-candle-stand-2", "Tapered tealight holders"),
        ("wooden-candle-stand-3", "Ridged pillar candle stands"), ("wooden-candle-stand-4", "Tall taper candle stands"),
        ("wooden-candle-stand-5", "Faceted candle blocks"), ("wooden-candle-stand-6", "Turned candle stands"),
        ("wooden-candle-stand-7", "Square tealight blocks")]),
    ("chests", "IC", "Inlay chests", "Chests of drawers and bedside chests with an inlay design.", [
        ("bone-inlay-chest-1", "Chest of drawers, blue floral inlay design"), ("bone-inlay-chest-2", "Chest of drawers, green floral inlay design"),
        ("bone-inlay-chest-3", "Bedside chest, blue floral inlay design"), ("bone-inlay-chest-4", "Bedside chest, blue and white inlay design"),
        ("bone-inlay-chest-5", "Chest of drawers, grey and white geometric inlay design"),
        ("bone-inlay-chest-6", "Stripe pattern 3-drawer bone inlay chest"),
        ("bone-inlay-chest-7", "4-drawer dyed bone inlay chest")]),
    ("tables", "OW", "Inlay tables", "Tables with a bone inlay pattern.", [
        ("bone-inlay-coffee-table-38", "Round drum coffee table, black and white bone inlay sunburst"),
        ("bone-inlay-coffee-table-39", "Small round drum coffee table, black and white bone inlay sunburst"),
        ("bone-inlay-coffee-table-40", "Octagon coffee table, black and white bone inlay"),
        ("bone-inlay-stool-41", "Round stool, black and white bone inlay honeycomb"),
        ("bone-inlay-side-table-42", "Cube side table, black and white bone inlay"),
        ("bone-inlay-coffee-table-43", "Round coffee table, black and white bone inlay flower pattern")]),
]
# groups whose codes do not start at 1 (OW-38..43 are the owner's own design numbers): group id -> number of its first item
MTO_START = {"tables": 38}
# approved text of a design, used as the page text instead of "Design <code>. <group line>"
MTO_TEXT = {
    "RB-4": "Design RB-4. Salad bowl with two servers, three small bowls and a cake stand, in resin. The slab in the picture is for display, not included.",
    "WB-3": "Design WB-3. Chopping and serving board with a resin pour and two spatulas, with small chips set in the handle tip.",
    "OW-38": "Round drum coffee table with a sunburst pattern on top and stripes down the side. Bone inlay, black and white. Two sizes: 36 in across × 16 in high, or 30 in across × 16 in high. Made to order in India.",
    "OW-40": "Eight-sided coffee table with a pattern of nested lines on the top and sides. Bone inlay, black and white. 40 in across, 17 in high. Made to order in India.",
    "OW-41": "Small round stool or side table with a honeycomb pattern all over. Bone inlay, black and white. 16 in across, 18 in high. Made to order in India.",
    "OW-42": "Cube side table with a diamond line pattern on every face. Bone inlay, black and white. 16 × 16 × 16 in. Made to order in India.",
    "OW-43": "Round coffee table with a flower pattern on top and a patterned band on the side. Bone inlay, black and white. 42 in across, 18 in high. Made to order in India.",
    "IC-6": "Stripe pattern 3-drawer bone inlay chest. Bone inlay on wood. Three sizes: W39 × D16 × H34 in, W42 × D16 × H34 in, or W48 × D16 × H34 in. Made to order in India. Size confirmed on order.",
    "IC-7": "4-drawer dyed bone inlay chest. Bone inlay on wood. Three sizes: H30 × W30 × D16 in, H32 × W40 × D16 in, or H32 × W46 × D18 in. Made to order in India. Size confirmed on order."}
# alt text of a design picture (from next_batch_inlay_chests.csv image_alt, without the size)
MTO_ALT = {"IC-6": "Stripe pattern 3-drawer bone inlay chest, made to order", "IC-7": "4-drawer dyed bone inlay chest, made to order"}
MTO_HOLD = {"OW-39", "WB-3"}  # designs kept off the site (OW-39 merged into OW-38 as its 30 in size, 18 Nov)
# one listing with several sizes: code -> [(size label, price)]; the card shows "From <lowest>"
MTO_SIZES = {"OW-38": [("36 × 16 in", 90900), ("30 × 16 in", 70900)],
             "IC-6": [("W39 × D16 × H34 in", 55900), ("W42 × D16 × H34 in", 58900), ("W48 × D16 × H34 in", 64900)],
             "IC-7": [("H30 × W30 × D16 in", 42900), ("H32 × W40 × D16 in", 54900), ("H32 × W46 × D18 in", 63900)]}
MTO_N = sum(len(g[4]) for g in MTO) - len(MTO_HOLD)
# Made-to-order designs that have an owner-set price (D-241/D-242, 18 Nov 2026: IC-2 Rs 74,900 incl. packing, delivery extra)
MTO_PRICE = {
    'IC-1': (74900, 'Price includes packing. Delivery extra. Size confirmed on order.', 'Chest of drawers 30 L × 16 W × 30 H in'),
    'IC-2': (74900, 'Price includes packing. Delivery extra. Size confirmed on order.', 'Chest of drawers 30 L × 16 W × 30 H in'),
    'IC-3': (46900, 'Price includes packing. Delivery extra.', 'About 3-drawer bedside 18 L × 14 W × 26 H in'),
    'IC-4': (46900, 'Price includes packing. Delivery extra.', 'About 3-drawer bedside 18 L × 14 W × 26 H in'),
    'IC-5': (74900, 'Price includes packing. Delivery extra. Size confirmed on order.', '4-drawer chest 30 L × 16 W × 30 H in'),
    'IC-6': (55900, 'Delivery extra. Size confirmed on order.', 'W39 × D16 × H34 in'),
    'IC-7': (42900, 'Delivery extra. Size confirmed on order.', 'H30 × W30 × D16 in'),
    'OW-38': (90900, 'Delivery extra.', 'Round, 36 in across, 16 in high'),
    'OW-39': (70900, 'Delivery extra.', 'Round, 30 in across, 16 in high'),
    'OW-40': (114900, 'Delivery extra. Size confirmed on order.', 'Octagon, 40 in across, 17 in high'),
    'OW-41': (35900, 'Delivery extra. Size confirmed on order.', 'Round, 16 in across, 18 in high'),
    'OW-42': (41900, 'Delivery extra. Size confirmed on order.', 'Cube, 16 × 16 × 16 in'),
    'OW-43': (120900, 'Delivery extra. Size confirmed on order.', 'Round, 42 in across, 18 in high'),
    'PT-1': (1299, 'Ask us about delivery.', 'About round tray 14 in'),
    'PT-2': (1699, 'Ask us about delivery.', 'About oval tray 18 × 9 in'),
    'PT-3': (2799, 'Ask us about delivery.', 'About tray 14 × 9 in + bowl 10 in'),
    'PT-4': (899, 'Ask us about delivery.', 'About rect tray with handles 14 × 10 in'),
    'PT-5': (3499, 'Ask us about delivery.', 'About tray 14 × 7 in, bowl 10 in, 2 servers'),
    'PT-6': (1799, 'Ask us about delivery.', 'About 2 bowls 5 in + 1 spoon'),
    'PT-7': (2799, 'Ask us about delivery.', 'About tray 14 in + 2 bowls (8 and 5 in)'),
    'PT-8': (3499, 'Ask us about delivery.', 'About board 16 × 10 in, bowl 9 in, 2 servers'),
    'PT-9': (1699, 'Ask us about delivery.', 'About rect tray with handles 16 × 10 in, Warli'),
    'WB-1': (499, 'Ask us about delivery.', 'About board 14 × 9 in, engraved'),
    'WB-2': (499, 'Ask us about delivery.', 'About board 14 × 9 in, engraved'),
    'WB-4': (499, 'Ask us about delivery.', 'About board 14 × 9 in, engraved'),
    'WB-5': (499, 'Ask us about delivery.', 'About board 14 × 9 in, engraved'),
    'WB-6': (499, 'Ask us about delivery.', 'About board 14 × 9 in, engraved'),
    'WB-7': (1499, 'Ask us about delivery.', 'About board 14 × 9 in with pink resin pour'),
    'WB-3': (1899, 'Ask us about delivery.', 'About board 14 × 9 in with white resin pour + 2 spatulas'),
    'CS-2': (999, 'Ask us about delivery.', 'About set of 3 holders 6-10 in'),
    'CS-3': (999, 'Ask us about delivery.', 'About set of 3 holders 6-10 in'),
    'CS-1': (699, 'Ask us about delivery.', 'About 7 hexagon blocks 3 in'),
    'CS-4': (699, 'Ask us about delivery.', 'About 5 taper holders 4-10 in'),
    'CS-5': (699, 'Ask us about delivery.', 'About 5 faceted blocks 4-10 in'),
    'CS-6': (799, 'Ask us about delivery.', 'About 2 stands 4-8 in'),
    'CS-7': (799, 'Ask us about delivery.', 'About 2 stands 4-8 in'),
    'RB-1': (2599, 'Ask us about delivery.', 'About round platter 12 in, bowl 7 in, 2 servers'),
    'RB-2': (3199, 'Ask us about delivery.', 'About platter 12 in, bowl 8 in, small bowl 4 in, 2 servers'),
    'RB-3': (2999, 'Ask us about delivery.', 'About bowl 10 in, bowl 5 in, 3-section dish 14 × 5 in, 2 servers'),
    'RB-4': (4199, 'Ask us about delivery.', 'About salad bowl 10 in + 2 servers, 3 small bowls 4 in, cake stand 10 in'),
    'RB-5': (2799, 'Ask us about delivery.', 'About 3 stacked bowls + 1 tall vase'),
    'RB-6': (3599, 'Ask us about delivery.', 'About bowl 10 in, bowl 7 in, small bowl 3 in, oblong platter 14 × 6 in, 2 servers'),
    'BS-1': (1899, 'Ask us about delivery.', 'About 3-piece resin set, pump 7 in tall'),
    'BS-2': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
    'BS-3': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
    'BS-4': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
    'BS-5': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
    'BS-6': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
    'BS-7': (1899, 'Ask us about delivery.', 'About 4-piece resin set, pump 7 in tall'),
}
DESIGN_SIZE = {c: v[2] for c, v in MTO_PRICE.items()}
# D-1058 (25 Dec): the 30 x 16 x 30 in chests carry an approximate rate; every other piece of furniture is "Price on WhatsApp"
CHEST_APPROX = ("IC-1", "IC-2", "IC-5")
SIZE_TO_CONFIRM = {c for c, v in MTO_PRICE.items() if "Size confirmed on order" in v[1]}  # audit F527, kept when the figure goes
MTO_PRICE = {c: (37300, "Approx. price, final rate at order. GST and delivery extra. Size confirmed on order.", DESIGN_SIZE[c]) for c in CHEST_APPROX}
SIZES_ASK = {c: [sz for sz, _ in v] for c, v in MTO_SIZES.items()}  # sizes stay listed, without a figure
MTO_SIZES = {}
BULK_ONLY_PRICE = {'OW-32': 399, 'OW-03': 299, 'OW-33': 800}  # each, from 25 pieces (OW-16: rate not 'tay', audit F001)


FURNITURE = ("chests", "tables")  # sold one piece at a time: no 25-piece minimum line


def mto_pr(code):
    """(price text, note) for a priced design, else ("Price on WhatsApp", None)"""
    if code in MTO_SIZES:
        return "From " + rupee(min(p for _, p in MTO_SIZES[code])), MTO_PRICE[code][1]
    if code in MTO_PRICE:
        return ("Approx. " if code in CHEST_APPROX else "") + rupee(MTO_PRICE[code][0]), MTO_PRICE[code][1]
    return "Price on WhatsApp", None


def bulk_line(key):
    u = "sets" if key in SET_KEYS else "pieces"
    if key not in BULK_ONLY_PRICE:  # gold-flake: the page states no size, so no number
        return f"Price on WhatsApp, from 25 {u}"
    return f"{rupee(BULK_ONLY_PRICE[key])} each, from 25 {u}"


def mto_items():
    for gid, pre, title, line, items in MTO:
        for i, (f, n) in enumerate(items, MTO_START.get(gid, 1)):
            if f"{pre}-{i}" in MTO_HOLD: continue
            yield gid, f"{pre}-{i}", f, n


def mto_msg(code, n):
    return f"Hello Woodkari, I am asking about design {code}: {n}\nQuantity: "


# Acacia wood, made to order (code prefix OW). Batch 1, 16 Nov: 8 items, READ from agency-research
# businesses/woodkari/site/catalogue_batch1.csv (name, price_mode, site_price, bulk_price_25plus, label, material).
# price = one piece (None = "bulk only 500+": no single-piece price is shown). bulk = each at 25 or more
# (for a bulk-only item: the "from" price a piece). Sizes are NOT confirmed, so no size is stated anywhere.
# what = one plain sentence that only restates the name. views = what pictures a-f show (alt text), read off the pictures.
# Pictures: img/m-ow-01-a.webp ... -f.webp (+ -600), made by build/mto_images.py ow OW-01 ...
OW_GID, OW_TITLE, OW_CHIP = "acacia", "Mango wood, made to order", "Mango wood"  # D-614: shown as mango; the id "acacia" stays so old links work
OW_MATERIAL = "Mango wood. Other woods on request"
MG_TITLE, MG_CHIP = "Mango wood, made to order", "Mango wood"
OW_MATERIAL_MANGO = "Mango wood. Other woods on request."
OW_SIZE = "We confirm the size on WhatsApp."
OW_BULK_FROM = 25  # pieces: the lower price each starts here (single-piece items)
OW_BULK_MIN = 500  # pieces: the minimum for the "bulk only" items
# 28 Dec (D-1109): OW-18, 33, 36 and 37 have a new main picture; skip="bcdef" leaves the older views out. The files stay in img/.
OW = [
    dict(code="OW-01", size="14 × 10 × 1.5 in (36 × 25 × 3.8 cm)", name="Scalloped-edge rectangular tray", price=None, bulk=None,
         what="A rectangular tray with a scalloped edge.",
         views=["on a white background", "top view", "close-up of the scalloped edge", "side view",
                "in use on a table, holding a bowl of fruit and a napkin", "two trays stacked"]),
    dict(code="OW-03", size="6 in across, 3 in deep (15 × 7.5 cm)", name="Plain round wooden bowl", price=None, bulk=299, skip="f",
         what="A plain round wooden bowl.",
         views=["on a white background", "top view", "close-up of the rim", "side view",
                "in use, filled with apples and oranges", "three bowls nested one inside another"]),
    dict(code="OW-08", size="Board 14 × 9 in plus a 5 in handle (36 × 23 cm + 13 cm)", name="Serving board with heart-shaped handle", price=None, bulk=None,
         what="A serving board with a heart-shaped handle.",
         views=["on a white background", "top view", "close-up of the heart-shaped handle", "side view",
                "in use, with sliced bread, cheese and strawberries", "three boards fanned out"]),
    dict(code="OW-16", size="Coasters 4 × 4 in (10 × 10 cm), with a slotted stand", name="Square coaster set with slotted stand", price=None, bulk=None,
         what="A set of square coasters with a slotted stand.",
         views=["on a white background, coasters standing in the stand and one lying beside it", "top view",
                "close-up of the coasters in the slots", "side view",
                "in use on a kitchen counter, a cup of coffee on one coaster", "two sets side by side"]),
    dict(code="OW-18", size="16 × 11 × 2 in (41 × 28 × 5 cm)", skip="bcdef", name="Rectangular tray with handle cut-outs and sloped walls", price=None, bulk=None,
         what="A rectangular tray with sloped walls and handle cut-outs.",
         views=["on a white background", "top view", "close-up of a handle cut-out", "side view",
                "in use, carrying a teapot, two cups of tea and biscuits", "two trays stacked"]),
    dict(code="OW-25", size="Set of 3, about 3, 6 and 9 in tall (8, 15, 22 cm)", name="Turned candle stands with metal tops, set of 3", price=None, bulk=None, unit="set",
         what="A set of three turned candle stands with metal tops.",
         views=["on a white background", "top view", "close-up of a metal top", "side view, three heights",
                "in use, holding three taper candles", "the three stands grouped together"]),
    dict(code="OW-32", size="12 in across, 1 in rim (30 × 2.5 cm)", name="Round flat tray with low rim", price=None, bulk=350, skip="b",
         what="A round, flat tray with a low rim.",
         views=["on a white background", "top view", "close-up of the low rim", "side view",
                "in use, carrying a teapot and two cups of tea", "three trays stacked"]),
    dict(code="OW-33", size="16 × 11 × 2.5 in (41 × 28 × 6.4 cm)", skip="bcdef", name="Rectangular tray with oval handle cut-outs", price=None, bulk=800,
         what="A rectangular tray with oval handle cut-outs.",
         views=["on a white background", "top view", "close-up of an oval handle cut-out", "side view",
                "in use, holding a loaf of bread, a jar of jam and a knife", "three trays stacked"]),
    dict(code="OW-36", wood="mango", size="8 × 8 × 3 in (20 × 20 × 7.6 cm)", skip="bcdef", name="9-compartment wooden box with glass lid", price=2799, bulk=530, pack=2,
         what="Square box with nine compartments under a glass lid, for spices, dry fruit or small items.",
         views=["on a white background", "top view", "close-up of the corner and the glass lid", "side view",
                "in use, holding nine different spices", "three boxes stacked"]),
    dict(code="OW-37", wood="mango", size="4.75 × 4.75 × 1.25 in (12 × 12 × 3.2 cm)", skip="bcdef", name="4-compartment open wooden box", price=3399, bulk=None, pack=10,
         what="Small open tray with four compartments, for tea bags, sugar or snacks.",
         views=["on a white background", "top view", "close-up of a compartment and the corner", "side view",
                "in use, holding tea bags, sugar cubes, cardamom and biscuits", "three boxes stacked"]),
]
# 28 Dec A982: off the site until a maker says yes (metal tops)
OW = [x for x in OW if x["code"] != "OW-25"]
# Boxes, made to order (19 Nov batch, D-279). READ from agency-research businesses/woodkari/site/next_batch_inlay_chests.csv:
# only rows with a price and a real size (not "andaza"), box prices checked against each other (a larger box never costs less).
# sizes = [(size, price)]; pics = [(letter, alt text)]; the "e" size picture is used only where its labels equal a listed size.
BX_GID, BX_TITLE, BX_CHIP = "boxes", "Boxes, made to order", "Boxes"
SIZE_ON_ORDER = {"IC-N01", "PX-03",  # audit F527: the rate book has no row for these sizes yet; F528: PX-03 size is a guess
                 "OW-03", "OW-08", "OW-16", "OW-32"}  # audit F528: rate book size "(andaza)"
BX = [
    dict(code="IC-N01", grp="boxes", name="Floral bone inlay jewellery box, small rectangular",
         sizes=[("150 x 100 mm", None), ("250 x 150 mm", None)],  # None: cost not on file, rate not 'tay' (F001)
         pics=[("a", "Floral bone inlay jewellery box, small rectangular, made to order"),
               ("b", "Floral bone inlay jewellery box, small rectangular, made to order, open"),
               ]),
]
# Painted pieces, hand-painted on wood (owner, D-280); same row rules; added to the painted group.
PXL = [
    dict(code="PX-01", grp="painted", name='Printed rectangular serving tray, painted print', sizes=[('10x10 in', 1499), ('14x10 in', 1699)],
         pics=[('a', 'Printed rectangular serving tray, painted print, made to order'), ('b', 'Printed rectangular serving tray, painted print, made to order, second view'), ('e', 'Printed rectangular serving tray, painted print, made to order, 10x10 in')]),
    dict(code="PX-02", grp="painted", name='Printed round serving tray', sizes=[('10 in', 1199), ('12 in', 1499), ('14x14 in', 1799)],
         pics=[('a', 'Printed round serving tray, made to order'), ('b', 'Printed round serving tray, made to order, second view'), ('e', 'Printed round serving tray, made to order, 10 in')]),
    dict(code="PX-03", grp="painted", name='Meena/pichwai round tray, set of 2', sizes=[('7x7 + 8x8 in pair', 899), ('10x10 in pair', 1099)],
         pics=[('a', 'Meena/pichwai round tray, set of 2, made to order'), ('b', 'Meena/pichwai round tray, set of 2, made to order, second view'), ('e', 'Meena/pichwai round tray, set of 2, made to order, 7x7 + 8x8 in pair')]),
    dict(code="PX-04", grp="painted", name='Printed oval tray, no handle', sizes=[('250x150 mm', 1499), ('12x8 in', 2999)],
         pics=[('a', 'Printed oval tray, no handle, made to order'), ('b', 'Printed oval tray, no handle, made to order, second view'), ('e', 'Printed oval tray, no handle, made to order, 250x150 mm')]),
    dict(code="PX-05", grp="painted", name='Gold-print floral painted tray, rectangular', sizes=[('10x14x2 in', 1199)],
         pics=[('a', 'Gold-print floral painted tray, rectangular, made to order'), ('b', 'Gold-print floral painted tray, rectangular, made to order, second view'), ('e', 'Gold-print floral painted tray, rectangular, made to order, 10x14x2 in')]),
    dict(code="PX-06", grp="painted", name='Meena rectangular tray', sizes=[('Custom size on request', 2399)],
         pics=[('a', 'Meena rectangular tray, made to order'), ('b', 'Meena rectangular tray, made to order, second view')]),  # 28 Dec A982: view e has a size drawn on it; 31 Dec: no fixed size printed, size not proven
    dict(code="PX-08", grp="painted", name='Large printed painted tray', sizes=[('16x12 in', 3599)],
         pics=[('a', 'Large printed painted tray, made to order'), ('b', 'Large printed painted tray, made to order, second view'), ('e', 'Large printed painted tray, made to order, 16x12 in')]),
    dict(code="PX-09", grp="painted", name='Small printed gift tray', sizes=[('8x10 in', 899)],
         pics=[('a', 'Small printed gift tray, made to order'), ('b', 'Small printed gift tray, made to order, second view'), ('e', 'Small printed gift tray, made to order, 8x10 in')]),
    dict(code="PX-10", grp="painted", name='Meena round bowl, mango wood', sizes=[('5 in', 899), ('8 in', 1199), ('10 in', 1399)],
         pics=[('a', 'Meena round bowl, mango wood, made to order'), ('b', 'Meena round bowl, mango wood, made to order, second view'), ('e', 'Meena round bowl, mango wood, made to order, 5 in')]),
    dict(code="PX-11", grp="painted", name='Floral-print serving bowl', sizes=[('6 in', 899), ('8 in', 1499), ('10 in', 2699)],
         pics=[('a', 'Floral-print serving bowl, made to order'), ('b', 'Floral-print serving bowl, made to order, second view')]),
    dict(code="PX-14", grp="painted", name='Nesting printed bowl set of 3', sizes=[('3, 4, 5 in set', 2399)],
         pics=[('a', 'Nesting printed bowl set of 3, made to order'), ('b', 'Nesting printed bowl set of 3, made to order, second view'), ('e', 'Nesting printed bowl set of 3, made to order, 3, 4, 5 in set')]),
    dict(code="PX-15", grp="painted", name='Printed plate and bowl set', sizes=[('plate 10 in + bowl 3 in', 2099), ('12 in + 6 in', 2999)],
         pics=[('a', 'Printed plate and bowl set, made to order'), ('b', 'Printed plate and bowl set, made to order, second view'), ('e', 'Printed plate and bowl set, made to order, plate 10 in + bowl 3 in')]),
    dict(code="PX-16", grp="painted", name='Printed round platter / plate', sizes=[('6 in', 1199), ('12 in', 1499)],
         pics=[('a', 'Printed round platter / plate, made to order'), ('b', 'Printed round platter / plate, made to order, second view'), ('e', 'Printed round platter / plate, made to order, 6 in')]),
]
PXL, BX = [p for p in PXL if p["code"] in {"PX-02", "PX-03", "PX-04", "PX-05", "PX-06", "PX-09", "PX-16"}], [b for b in BX if b["code"] == "IC-N01"]  # D-301 19 Nov: 5 back after Checker + owner OK; 21 Nov owner "photo laga do": PX-16 + IC-N01 (a,b only) back; PX-06 back after Checker 21 Nov; rest HIDDEN (owner D-288)
PXL = [dict(x, sizes=[(sz, None) for sz, _ in x["sizes"]]) for x in PXL]  # D-1051: no one-piece price
NB = PXL + BX  # D-301: the 5 painted pages. Rest HIDDEN 19 Nov (D-288; PXL + BX come back only after new photos pass full-size check + owner OK)
NB_BY = {x["code"]: x for x in NB}
PX_LINE = "Hand-painted on wood."
# ---- Listings of 22 Nov (owner: "100 listing tayyar rakho, approval karte hi live kar dena") ----
# Product data: agency-research businesses/woodkari/site/listings_22nov.csv (path can be changed with WK_LISTINGS_CSV).
# A code renders ONLY if (1) it is a line in build/listings_live.txt, (2) its CSV row has status READY, and (3) its main picture a has a row in
# build/photo_pass.csv (key m-<code>-a). Of its a/b/e pictures only those with a photo_pass row (and an existing source file) are shown or copied.
# build/listings_live.txt is empty today, so the built site is the same as before.
LST_CSV = os.environ.get("WK_LISTINGS_CSV", "/home/user/agency-research/businesses/woodkari/site/listings_22nov.csv")
LST_PHOTOS = os.environ.get("WK_LISTINGS_PHOTOS", "/home/user/agency-research/businesses/woodkari/photos/ai")  # np/NP-01-a.png, n100/N100-001-a.png
LST_CSV2 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "listings_29nov.csv")  # the 82 READY pieces of 29 Nov (D-573), same columns
LST_PHOTOS2 = os.environ.get("WK_LISTINGS_PHOTOS2", "/home/user/agency-research/businesses/woodkari/items_200/pics")  # flat folder: SB-001-a.png
LST_VIEWS = {"a": "", "b": ", close view", "e": ", with its size marked"}


LST_PHOTOS_UZ = os.environ.get("WK_LISTINGS_PHOTOS_UZ") or next(iter(glob.glob("/home/user/agency-research/businesses/woodkari/makers/uz*/our_pics")), "uz-pics-missing")  # U-07.png -> listing UZ-007-a.png


def lst_src(sub, fn):
    if sub == "uz":
        return os.path.join(LST_PHOTOS_UZ, "U-%02d.png" % int(fn.split("-")[1]))
    return os.path.join(LST_PHOTOS2, fn) if sub == "flat" else os.path.join(LST_PHOTOS, sub, fn)


# F266: a material read only off a picture is not a promise. All UZ rows say so
# until a maker's yes is recorded: then add the code to MATERIAL_CONFIRMED.
MATERIAL_CONFIRMED = set()

# Headings must not state what the Material line calls unconfirmed (25 Dec). Used for the name, the description,
# alt text, meta and messages until the code is in MATERIAL_CONFIRMED. SB-018's picture and Material do not match its CSV name.
UNCONFIRMED_NAME = {
    "SB-018": "Off-white box with black stripe inlay",
    "UZ-002": "Photo frame with dark wood border",
    "UZ-005": "Mosaic square wooden coasters, set of 4",
    "UZ-009": "Set of 3 blue inlay photo frames",
    "UZ-013": "Striped natural wood and off-white photo frame",
    "UZ-018": "Wall mirror with black and white stripe inlay frame",
    "UZ-019": "Wall mirror with navy and white fine stripe inlay frame",
    "UZ-022": "Off-white box with black vertical stripe band",
    "UZ-023": "Off-white serving tray with black stripe inserts",
    "UZ-024": "Set of 2 stacked off-white boxes with black checker top",
    "UZ-025": "Round lidded box with tan and white stripes",
    "UZ-030": "Lidded box with navy and white stripe pattern and gold-colour knob",
    "UZ-031": "Square off-white tray with blue bands",
    "UZ-034": "Tray with blue and white stripe edges and wood base",
    "UZ-037": "Wooden table organiser for napkins and condiment bottles",
    "UZ-042": "Tray with navy and white stripes and gold-colour cut-out handles",
    "UZ-044": "Wooden cutlery caddy with carved chevron band and black handles",
    "UZ-048": "Wooden cutlery holders with engraved spoon and fork on an oval tray",
    "UZ-049": "Cutlery caddy with brown and gold marbled look",
    "UZ-051": "Black and cream striped photo frame",
    "UZ-061": "Wood photo frame with white patches",
    "UZ-063": "Rectangular tray with blue and white stripes",
    "UZ-065": "Set of 2 round wooden trays with red and green stripe rim",
    "UZ-068": "Two-tone scallop-disc photo frame",
    "UZ-072": "Grey tray with black stripe band and handle cut-outs",
    "UZ-082": "Round wall mirror with grey quatrefoil border",
    "UZ-084": "Round mirror with cream border and gold-colour triangles",
    "UZ-085": "Rectangular wall mirror with black and white herringbone frame",
    "UZ-086": "Round sunburst mirror with cream and black wedges",
    "UZ-087": "Rectangular mirror with blue and white chevron frame",
    "UZ-090": "Green block-print photo frame with wood edge",
    "UZ-095": "Lidded box in green, pink and black plaid with gold-colour diamond clasp",
    "UZ-098": "Set of 2 wooden boards with black and white checker and stripe end",
    "UZ-113": "Off-white inlay serving tray with handle cut-outs",
    "UZ-122": "Set of 2 black and cream photo frames with gold-colour chevron inlay",
    "UZ-125": "Photo frame with white top and wood block bottom",
    "UZ-126": "Set of 3 mitred wood photo frames with off-white edge",
    "UZ-127": "Square wooden tray with black ring handles",
    "UZ-128": "Set of 3 herringbone photo frames with black corner blocks",
    "UZ-131": "Cream photo frame with black stripe and gold-colour edge",
    "UZ-133": "Wooden photo frame with white stripe inlay",
    "UZ-134": "Octagonal wooden tray with gold-colour handles",
    "UZ-136": "Set of 3 blue block-print photo frames",
    "UZ-137": "Cream ribbed photo frame with gold-colour blocks",
    "UZ-138": "White photo frame with small gold-colour inlays",
    "UZ-139": "Two-tone photo frame, white on one side and wood block on the other",
    "UZ-142": "X-shaped wooden coasters, set of 4",
    "UZ-149": "Scalloped wooden tile photo frame",
    "UZ-155": "Tissue box on a wooden board",
    "UZ-157": "Carved WELCOME hanging sign",
    "UZ-158": "Paddle board with engraved roses and strap, walnut finish",
    "UZ-159": "Wooden boards with grey-blue handles",
    "UZ-165": "Black and cream tile photo frames",
    "UZ-171": "Wooden trays, bowls and servers with tropical print lining",
}


def shown_name(code, title, what):
    """(name, description) with the unconfirmed material left out; the description starts with the CSV title"""
    new = UNCONFIRMED_NAME.get(code)
    if not new or code in MATERIAL_CONFIRMED:
        return title, what
    if not what.startswith(title):
        sys.exit(f"UNCONFIRMED NAME: {code} description no longer starts with its title")
    return new, new + what[len(title):]


def shown_material(code, material):
    if (code.startswith("UZ-") or code == "SB-018") and code not in MATERIAL_CONFIRMED and "on request" not in material.lower():
        return f"{material} (to be confirmed with your quote)"
    return material


WOOD_ONLY = {"N100-033", "NP-11", "NP-12"}  # the kind of wood is not confirmed for these pieces


def wood_only(code, text):
    if code not in WOOD_ONLY:
        return text
    text = text.replace(", in mango wood", "").replace("Mango wood", "Wood")
    assert "mango" not in text.lower(), (code, text)
    return text


def shown_moq(title, moq):
    """F296: a set is counted and priced as one set, so its minimum is in sets, not pieces"""
    return re.sub(r"\bpieces\b", "sets", moq) if re.search(r"\bsets?\b", title, re.I) else moq


# audit F052, D-278: the picture was invented by AI (audit 3 Dec, overrides_3dec.json). No page, card, link or
# search entry even if listings_live.txt names the code; the old page address goes to the category page.
HIDE = {"N100-008": "inlay-trays.html", "N100-014": "resin-trays.html", "N100-038": "boxes.html", "N100-039": "boxes.html",
        "SB-099": "boards.html"}  # 28 Dec A982: picture reads as stone, no maker found
LST_SKIPPED = []  # codes in listings_live.txt that got no page (audit F438: the build stops)


def pictures_off():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pictures_off.txt"), encoding="utf-8") as f:
        return {x.split("#")[0].strip() for x in f} - {""}


PIC_OFF = pictures_off()


def load_listings():
    import csv
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        with open(os.path.join(base, "build", "listings_live.txt"), encoding="utf-8") as f:
            codes = [x.split("#")[0].strip() for x in f]
    except FileNotFoundError:
        return []
    codes = [c for c in codes if c and c not in HIDE]
    if not codes:
        return []
    with open(LST_CSV, newline="", encoding="utf-8") as f:
        rows = {r["code"].strip(): r for r in csv.DictReader(f)}
    if os.path.exists(LST_CSV2):
        with open(LST_CSV2, newline="", encoding="utf-8") as f:
            rows.update({r["code"].strip(): r for r in csv.DictReader(f)})
    with open(os.path.join(base, "build", "photo_pass.csv"), newline="", encoding="utf-8") as f:
        passed = {r["image_file"].strip() for r in csv.DictReader(f) if r["passed_by"].strip()}
    out = []
    for c in codes:
        r = rows.get(c)
        if not r:
            LST_SKIPPED.append(c + " (no CSV row)"); continue
        if r["status"].strip() != "READY":
            LST_SKIPPED.append(c + " (status is not READY)"); continue
        files = r["photos"].split()
        pics = [(x[:-4].rsplit("-", 1)[1], f"m-{c.lower()}-{x[:-4].rsplit('-', 1)[1]}", x) for x in files]  # (view letter, photo_pass key, source file)
        sub = "uz" if c.startswith("UZ-") else "np" if c.startswith("NP-") else ("flat" if c[:3] in ("SB-", "DR-") else "n100")
        pics = [t for t in pics if t[1] in passed and os.path.exists(lst_src(sub, t[2]))]  # per picture: only those with a photo_pass row are shown
        if c in PIC_OFF:
            pics = []
        elif not any(t[0] == "a" for t in pics):
            LST_SKIPPED.append(c + " (main picture a not in photo_pass.csv or file missing)"); continue
        m = re.search(r"₹\s*([\d,]+)", r["price_text"])
        name, what = shown_name(c, r["title"], r["short_desc"])
        what = wood_only(c, what)
        out.append(dict(code=c, name=name, cat=r["category"], what=what, material=wood_only(c, shown_material(c, r["material"])), size=r["size_text"], moq=shown_moq(r["title"], r["moq"]),
                        price=int(m.group(1).replace(",", "")) if m else None, price_text=r["price_text"], sub=sub,
                        pics=[(x, k, fn) for x, k, fn in pics]))
    return out


LST = load_listings()
NOPIC_TEXT = "Picture coming soon. Ask us on WhatsApp."
NOPIC = f'<div class="nopic">{NOPIC_TEXT}</div>'


def pictured_first(cards, html_of=lambda c: c):
    """cards without a picture go to the end (stable)"""
    return sorted(cards, key=lambda c: 'class="nopic"' in html_of(c))


LST_BY = {x["code"]: x for x in LST}


def lst_gid(cat):
    return "l-" + re.sub(r"[^a-z0-9]+", "-", cat.lower()).strip("-")


def lst_cats():
    seen = []
    for x in LST:
        if x["cat"] not in seen:
            seen.append(x["cat"])
    return sorted(seen)


def lst_images():
    """web copies (1200 and 600 px) of the pictures of live listings only; existing files are left alone"""
    if not LST:
        return
    from PIL import Image
    imgdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")
    for it in LST:
        for _, key, fn in it["pics"]:
            if os.path.exists(os.path.join(imgdir, key + ".webp")) and os.path.exists(os.path.join(imgdir, key + "-600.webp")):
                continue
            im = Image.open(lst_src(it["sub"], fn)).convert("RGB")
            if im.width != im.height:
                n = max(im.size); sq = Image.new("RGB", (n, n), im.getpixel((0, 0))); sq.paste(im, ((n - im.width) // 2, (n - im.height) // 2)); im = sq
            for size, suf in ((1200, ""), (600, "-600")):
                im.resize((size, size), Image.LANCZOS).save(os.path.join(imgdir, key + suf + ".webp"), "WEBP", quality=78, method=6)


ALL_N = MTO_N + len(OW) + len(NB) + len(LST)  # every card on designs.html


def bx_key(code, x="a"):
    return f"m-{code.lower()}-{x}"


def bx_price(p):
    return rupee(p) if p else "Price on WhatsApp"


def bx_from(it):
    if not all(p for _, p in it["sizes"]):
        return "Price on WhatsApp"
    lo = min(p for _, p in it["sizes"])
    return ("From " if len(it["sizes"]) > 1 else "") + rupee(lo)


def bx_card(it, anchor=False):
    aid = f' id="{it["code"]}"' if anchor else ""
    return (f'<a class="p"{aid} href="{mto_page(it["code"])}"><div class="ph"><img src="{UP}img/{bx_key(it["code"])}-600.webp" alt="{e(it["pics"][0][1])}" width="600" height="600" loading="lazy"><span class="tag">Made to order</span></div>'
            f'<h3>{e(it["name"])}</h3><p class="sh">Design {it["code"]} · made on order</p><p class="pr">{bx_from(it)}</p></a>')


def nb_grp(it):
    return (BX_GID, BX_CHIP) if it["grp"] == "boxes" else ("painted", "Painted trays and bowls")


# 3 Dec 2026 material patch (D-653): these painted-group pages state this surface in place of "Hand-painted on wood"
PX_SURFACE = {"PX-02": "Printed enamel (meena-style) surface on wood", "PX-04": "Printed enamel (meena-style) surface on wood", "PX-05": "Gold print on enamel (meena-style) surface on wood", "PX-09": "Printed enamel (meena-style) surface on wood", "PX-16": "Printed enamel (meena-style) surface on wood"}


def page_bx(it):
    code, n = it["code"], it["name"]
    lede = f"Design {code}. {n}." + (f" {PX_SURFACE.get(code, 'Hand-painted on wood')}." if it["grp"] == "painted" else "") + " Made to order in India."
    top = bx_from(it)
    priced = all(p for _, p in it["sizes"])
    sizes_txt = ", ".join(f"{a} {rupee(b)}" if priced else a for a, b in it["sizes"])
    btn = "Order on WhatsApp" if priced else "Ask the price on WhatsApp"
    start = f"I want to order design {code}: {n}." if priced else f"please send me the price of design {code}: {n}."
    msg = f"Hello Woodkari, {start}\nSize ({sizes_txt}):\nQuantity:\nMy city and PIN code: "
    keys = [bx_key(code, x) for x, _ in it["pics"]]
    figs = "".join(
        f'<figure><img src="{UP}img/{k}.webp" alt="{e(v)}" width="1200" height="1200"{"" if j == 0 else " loading=lazy"}><figcaption>Design picture · made to order</figcaption></figure>'
        for j, (k, (_, v)) in enumerate(zip(keys, it["pics"])))
    rows = "".join(f'<li><b>{e(a)}</b><span>{bx_price(b)}</span></li>' for a, b in it["sizes"])
    more = "\n".join(clean_card(bx_card(x)) for x in [y for y in NB if y["grp"] == it["grp"] and y["code"] != code][:3])
    offer = {"offers": {"@type": "AggregateOffer", "priceCurrency": "INR", "lowPrice": min(p for _, p in it["sizes"]), "highPrice": max(p for _, p in it["sizes"]), "availability": "https://schema.org/MadeToOrder"}} if priced else {}
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": n, "sku": code, "image": f"{SITE}/img/{keys[0]}.webp",
                     "description": lede, "brand": {"@type": "Brand", "name": "Woodkari"}, **offer})
    meta = f"Sizes and prices: {sizes_txt}." if priced else f"Sizes: {sizes_txt}. Price on WhatsApp."
    return head(fit_title(n, code), fit(f"{n}. Design {code}. Made to order. {meta}", f"{n}. Made to order. {top}."),
                mto_page(code), f"{keys[0]}-600.webp") + f"""<body class="has-stick">
{header('mto')}
<main id="main"><div class="wrap">
<p class="crumb"><a href="designs.html">Made to order</a> / <a href="designs.html#g-{nb_grp(it)[0]}">{e(nb_grp(it)[1])}</a> / {code}</p>
<div class="pd">
{gallery(keys, figs)}
<div class="buy">
<h1>{e(n)}</h1>
<p class="pr">{top}</p>
<ul class="facts">{rows}</ul>
<p class="note">{"Prices are for one piece. " if priced else ""}Ask us about delivery on WhatsApp.{" Size confirmed on order." if code in SIZE_ON_ORDER else ""}</p>
<p class="note">{moq_line(n)}</p>
<p class="note">Made to order. We tell you the making time on WhatsApp.</p>
<div class="row"><a class="btn pri wide" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
<p class="lede">{e(lede)}</p>
<a class="lnk more-l" href="designs.html">All {ALL_N} designs{ARROW}</a>
</div>
</div>
{('<section class="sec"><div class="hdr"><div><h2>More made to order</h2><p>' + HONEST + '</p></div></div><div class="grid more3">' + more + '</div></section>') if more else ''}
</div></main>
<div class="stick">{"<b>" + e(top) + "</b>" if priced else ""}<a class="btn pri" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
{footer()}
<script type="application/ld+json">{ld}</script>
</body></html>
"""


def ow_wood(it):
    return it.get("wood", "acacia")


def ow_key(code, x="a"):
    return f"m-{code.lower()}-{x}"


def ow_price_lines(it):
    """the two price lines of a single-piece item, or the one line of a bulk-only item"""
    if it["price"] and it.get("unit") == "set":
        second = f"{rupee(it['bulk'])} a set" if it["bulk"] else "ask on WhatsApp"
        return f"{rupee(it['price'])} for the set of 3", f"{OW_BULK_FROM} sets or more: {second}"
    if it.get("pack"):  # sold only in packs (D-430): the price is the pack price, never a single-piece price
        more = f"{rupee(it['bulk'])} per piece" if it["bulk"] else "ask on WhatsApp."
        return f"Pack of {it['pack']} {rupee(it['price'])}", f"{OW_BULK_FROM} pieces or more: {more}"
    if it["price"] and it["bulk"] is None:  # no settled 25+ rate for the public (rate book status not 'tay', F001)
        return rupee(it["price"]), f"{OW_BULK_FROM} pieces or more: ask on WhatsApp"
    if it["price"] and it["code"] == "OW-36":
        return rupee(it["price"]), f"{OW_BULK_FROM} pieces or more: {rupee(it['bulk'])} per piece"  # D-366, D-378
    if it["price"]:
        return rupee(it["price"]), f"{OW_BULK_FROM} pieces or more: {rupee(it['bulk'])} each"
    return bulk_line(it["code"]), ""


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def mto_page(code):
    return f"design-{code.lower()}.html"


# 25 Dec: new main pictures (ops/checks/2026-12-25-site-main-8.md). These older views show a differently patterned
# piece than the new main picture, so the gallery leaves them out. The files stay in img/.
VIEWS_OFF = {"bone-inlay-chest-1": "abcde", "bone-inlay-chest-2": "abcde", "bone-inlay-coffee-table-40": "f",
             # f has white marks on the top; OW-43: b has smudged patches, e is now the main picture (the same file)
             "bone-inlay-side-table-42": "f", "bone-inlay-coffee-table-43": "be"}


def mto_pics(f):
    """main picture first, then the extra angles that have been checked and converted (img/m-<f>-a.webp ... -e.webp)"""
    return [f"m-{f}"] + [f"m-{f}-{x}" for x in "abcdef" if x not in VIEWS_OFF.get(f, "") and os.path.exists(os.path.join(ROOT, "img", f"m-{f}-{x}.webp"))]




def e(s):
    return html.escape(str(s), quote=True)


def rupee(n):
    s = str(int(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts + [tail])
    return "₹" + s


def wa(text):
    return "https://wa.me/" + WHATSAPP + "?text=" + urllib.parse.quote(text)


# SEO (17 Nov, seo_plan_16nov.md rows 10-11): titles carry the product kind and "Made to Order", kept to about 60 characters.
TITLE_MAX = 60
SEO_KIND = {"painted": "Painted ", "bath": "Resin ", "bowls": "Resin ", "candles": "Wooden ", "chests": "", "tables": "", OW_GID: "Mango wood ", "mango": "Mango wood "}


def seo_name(gid, n):
    """the page's own name with the kind of piece in front (the kind is the group heading on designs.html)"""
    if gid == "boards":  # "Board, engraved sprig" -> "Wooden board, engraved sprig"; "Dark board" -> "Dark wooden board"
        return n.replace("Board", "Wooden board", 1) if n.startswith("Board") else n.replace(" board", " wooden board", 1)
    k = SEO_KIND.get(gid, "")
    return k + (n[0].lower() + n[1:] if k else n)


DESC_MAX = 160


CODE_IN_TITLE = {"SB-099"}  # too long for both: keep the design code rather than "Made to Order"


def fit_title(seo, code):
    for t in (f"{seo} ({code}) | Made to Order", *([f"{seo} ({code})"] if code in CODE_IN_TITLE else []), f"{seo} | Made to Order", f"{seo} ({code})"):
        if len(t) <= TITLE_MAX:
            return t
    return short_title(seo)


def short_title(t):
    """a name over TITLE_MAX loses its last " with ..." part if 30+ characters stay (a cut at a comma would drop part of a set); else it stays long and Google cuts it (SEO 13 Dec)"""
    if len(t) <= TITLE_MAX:
        return t
    best = ""
    for sep in (" with ",):
        i = t.rfind(sep, 0, TITLE_MAX + 1)
        if i >= 30 and i > len(best):
            best = t[:i]
    return best or t


def fit(*options):
    """the first text that fits DESC_MAX (else the last, shortest one)"""
    return next((t for t in options if len(t) <= DESC_MAX), options[-1])


WA_ICON = '<svg class="i" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2.2a9.7 9.7 0 0 0-8.4 14.6L2.3 21.8l5.1-1.3A9.7 9.7 0 1 0 12 2.2Zm0 17.7a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 19.9Zm4.4-6c-.2-.1-1.4-.7-1.7-.8-.2-.1-.4-.1-.5.1l-.8.9c-.1.2-.3.2-.5.1a6.6 6.6 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.5-.4h-.5a.9.9 0 0 0-.7.3 2.8 2.8 0 0 0-.9 2.1 4.9 4.9 0 0 0 1 2.6 11.2 11.2 0 0 0 4.3 3.8c1.6.7 2.2.7 3 .6.5-.1 1.4-.6 1.6-1.1.2-.6.2-1 .1-1.1l-.5-.3Z"/></svg>'
ARROW = ""  # no arrows after links (22 Dec); arrows stay only where something moves (gallery, back, sub-menu)
MAIL = '<svg class="i" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg>'
MENU_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7.5h16"/><path d="M4 12h16"/><path d="M4 16.5h16"/></svg>'
SEARCH_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg>'
IG_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4.5"/><circle cx="12" cy="12" r="3.6"/><circle cx="16.6" cy="7.4" r=".5" fill="currentColor"/></svg>'
WA_OUT = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20l1.2-4.2A8 8 0 1 1 8.3 19z"/><path d="M9.4 8.9c0 3.1 2.6 5.7 5.7 5.7l1-1.4-1.8-.9-.9.7c-.9-.4-1.8-1.3-2.2-2.2l.7-.9-.9-1.8z"/></svg>'
X_ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>'
# drawer menu: one small drawn mark per row, same grid and stroke as the header icons (owner list 20 Nov, point 7)
_DI = '<svg class="di" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
DR_ICON = {
    "all": _DI % '<rect x="4.5" y="4.5" width="6" height="6" rx="1"/><rect x="13.5" y="4.5" width="6" height="6" rx="1"/><rect x="4.5" y="13.5" width="6" height="6" rx="1"/><rect x="13.5" y="13.5" width="6" height="6" rx="1"/>',
    "wood": _DI % '<path d="M5 19C5 10.5 10.5 5 19 5c0 8.5-5.500 14-14 14Z"/><path d="M5 19 13.500 10.500"/>',
    "resin": _DI % '<path d="M12 3.800c3.400 3.900 5.500 7 5.500 9.900a5.500 5.500 0 0 1-11 0c0-2.900 2.100-6 5.500-9.900Z"/><path d="M9.300 14.300a2.800 2.800 0 0 0 2 2.300"/>',
    "logo": _DI % '<rect x="4" y="4" width="16" height="16" rx="3.500"/><path d="m8 9.500 1.700 5 2.300-4.200 2.300 4.200 1.700-5"/>',
    "bulk": _DI % '<path d="m4 8 8-4 8 4v8l-8 4-8-4Z"/><path d="m4 8 8 4 8-4M12 12v8"/>',
    "ws": _DI % '<path d="M4 20V11l5 3v-3l5 3V5.500h6V20Z"/><path d="M8 20v-2.500M12 20v-2.500"/>',
    "faq": _DI % '<circle cx="12" cy="12" r="8.500"/><path d="M9.700 9.700a2.300 2.300 0 1 1 3.500 2c-.8.500-1.200 1-1.200 1.800"/><circle cx="12" cy="16.200" r=".5" fill="currentColor"/>',
}
DR_ICON = {k: v.replace(".500", ".5").replace(".200", ".2").replace(".300", ".3").replace(".800", ".8") for k, v in DR_ICON.items()}
CHEV = '<svg class="i ar" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9.5 6 6 6-6 6"/></svg>'
TARR = '<svg class="ta" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M14 6l6 6-6 6"/></svg>'
TBACK = '<svg class="tb" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg>'
PLUS = '<svg class="pl" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'

CSS = r"""
@font-face{font-family:"Hanken Grotesk";font-style:normal;font-weight:400 700;font-display:swap;src:url(fonts/hanken-grotesk-latin.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Hanken Grotesk";font-style:normal;font-weight:400 700;font-display:swap;src:url(fonts/hanken-grotesk-latin-ext.woff2) format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Instrument Serif";font-style:normal;font-weight:400;font-display:swap;src:url(fonts/instrument-serif-latin.woff2) format("woff2")}
@font-face{font-family:"Young Serif";font-style:normal;font-weight:400;font-display:swap;src:url(fonts/young-serif-latin.woff2) format("woff2")}

:root{--bg:#fff;--stone:#f2efe9;--stone-2:#e8e4da;--ink:#17201b;--soft:#56605a;--line:#e2dfd6;--green:#1d4a3a;--green-d:#143629;--green-l:#2b6450;--mist:#eaf0ec;--gold:#d6b877;--brass:#8a6a2c;--r:3px;
 --serif:"Instrument Serif","Iowan Old Style",Georgia,serif;  /* wordmark only */
 --young:"Young Serif",Georgia,serif;--head:var(--sans);--head-w:600;  /* headings: one switch. A = var(--sans) 600 (Hanken). B = var(--young) 400 */
 --sans:"Hanken Grotesk",system-ui,-apple-system,"Segoe UI",sans-serif;--ease:cubic-bezier(.16,1,.3,1)}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:128px;scrollbar-color:#b9c4bc transparent;scrollbar-width:thin;scrollbar-gutter:stable;interpolate-size:allow-keywords}
body{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.6 var(--sans);overflow-x:hidden;-webkit-tap-highlight-color:transparent;text-rendering:optimizeLegibility;caret-color:var(--green)}
::selection{background:var(--green);color:#fff}
img{max-width:100%;height:auto;display:block}
a{color:var(--green);text-underline-offset:4px;text-decoration-thickness:1px}
h1,h2,h3{font-family:var(--head);font-weight:var(--head-w);line-height:1.15;margin:0;color:var(--ink);text-wrap:balance;letter-spacing:0}
h1{font-size:clamp(32px,4.4vw,52px)}
h2{font-size:clamp(24px,2.8vw,34px)}
p{text-wrap:pretty}
button{font:inherit;color:inherit}
.i{flex:none}
.wrap{max-width:1280px;margin:0 auto;padding:0 18px}
@media(min-width:760px){.wrap{padding:0 36px}}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:8px 12px;z-index:50}
:focus-visible{outline:2px solid var(--green);outline-offset:3px;border-radius:2px}
.pv{background:#fff3c4;color:#4a3b00;text-align:center;font-size:14px;padding:6px}

/* header */
.hd{position:sticky;top:0;z-index:20;pointer-events:none}
.hd::before{content:"";position:absolute;inset:0 0 auto;height:62px;z-index:1;background:#fff;pointer-events:auto;transition:box-shadow .3s}
.hd.min::before{box-shadow:0 1px 0 var(--line),0 10px 30px -22px rgba(20,54,41,.5)}
.hd-top{position:relative;z-index:2;pointer-events:auto;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;height:62px}
.hd-l{display:flex;align-items:center;gap:6px}
.hd-r{display:flex;align-items:center;justify-content:flex-end;gap:6px}
.ib{display:inline-grid;place-items:center;width:44px;height:44px;border:0;background:transparent;color:var(--ink);cursor:pointer;border-radius:50%;transition:background-color .2s,color .2s}
.hd-l .ib{margin-left:-10px}.hd-r .ib{margin-right:-10px}
.logo{display:block;text-align:center;text-decoration:none;color:var(--ink);line-height:1}
.logo b{display:block;font:400 31px/1 var(--serif);letter-spacing:-.01em}
.logo small{display:block;font:600 11px/1 var(--sans);letter-spacing:.42em;margin:5px 0 0 .42em;color:var(--ink)}
.hd-note{display:none;font-size:14px;color:var(--soft)}
.hd-wa{display:none}
.hd-r{gap:0}.hd-r .ib{width:38px;height:38px}
.hd-ig{margin-right:0!important}
.hd-l .search{margin-left:-6px}
.hd-sb{display:none}
@media(min-width:900px){
 .hd-top,.hd::before{height:76px}
 .logo b{font-size:36px}
 .hd-note{display:block}
 .hd-l .menu{display:none}
 .hd-wa{display:none}
 .hd-r .ib{margin-right:0}
 .hd-r{gap:14px}.hd-r .ib{width:28px;height:44px;border-radius:8px;margin:0}.hd-waic{margin-right:-5.5px!important}.hd-r .ib svg{width:22px;height:22px;stroke-width:1.6}
 .hd-l .ib.search{display:none}.hd-sb{order:0}.hd-ig{order:1}.hd-waic{order:2}
 .hd-sb{display:flex;align-items:center;gap:6px;width:168px;height:40px;padding:0 12px;border:1px solid var(--line);border-radius:999px;color:var(--soft);background:#fff}
 .hd-sb svg{flex:none;width:17px;height:17px}
 .hd-sb input{flex:1;min-width:0;border:0;outline:0;background:transparent;font:400 14px/1 var(--sans);color:var(--ink)}
 .hd-sb input::-webkit-search-cancel-button{display:none}
 .hd-sb:focus-within{border-color:var(--green)}
}
.tabs{position:relative;background:#fff;pointer-events:auto;border-top:1px solid var(--line);border-bottom:1px solid var(--line);transition:transform .3s var(--ease),visibility 0s,box-shadow .3s}
.hd.sc .tabs{box-shadow:0 10px 30px -22px rgba(20,54,41,.5)}
.hd.min .tabs{transform:translateY(-101%);visibility:hidden;transition:transform .2s var(--ease),visibility 0s .2s}
.tabs nav{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:0 8px}
.tabs nav::-webkit-scrollbar{display:none}
.tabs a{position:relative;flex:none;padding:13px 12px;color:var(--ink);text-decoration:none;font-size:15.5px;font-weight:500;white-space:nowrap;transition:color .2s}
.tabs a::after{content:"";position:absolute;left:12px;right:12px;bottom:0;height:2px;background:var(--green);transform:scaleX(0);transform-origin:left;transition:transform .45s var(--ease)}
.tabs a[aria-current]{color:var(--green);font-weight:600}
.tabs a[aria-current]::after{transform:scaleX(1)}
@media(min-width:900px){.tabs nav{justify-content:center;gap:22px}.tabs a{padding:14px 12px}}

/* dialogs: drawer menu + search */
dialog{border:0;padding:0;color:var(--ink);max-width:none;max-height:none}
body:has(dialog[open]){overflow:hidden}
.drawer{position:fixed;inset:0 auto 0 0;margin:0;width:min(88vw,400px);height:100dvh;background:#fff;transform:translateX(-102%);transition:transform .25s var(--ease),overlay .25s allow-discrete,display .25s allow-discrete}
.drawer[open]{transform:none;transition-duration:.45s}
@starting-style{.drawer[open]{transform:translateX(-102%)}}
.drawer::backdrop,.srch::backdrop{background:rgba(12,30,22,.5);opacity:0;transition:opacity .25s,overlay .25s allow-discrete,display .25s allow-discrete}
.drawer[open]::backdrop,.srch[open]::backdrop{opacity:1;transition-duration:.45s}
@starting-style{.drawer[open]::backdrop,.srch[open]::backdrop{opacity:0}}
.dr-in{display:flex;flex-direction:column;height:100%;padding:10px 22px calc(26px + env(safe-area-inset-bottom));overflow-y:auto;overscroll-behavior:contain}
.dr-hd{display:flex;align-items:center;justify-content:space-between;height:56px;margin-bottom:6px}
.dr-hd b{font:400 26px/1 var(--serif)}
.dr-in .ib{margin-right:-10px}
.dr-nav a{display:flex;align-items:center;justify-content:space-between;padding:15px 0;border-bottom:1px solid var(--line);color:var(--ink);text-decoration:none;font:400 27px/1.1 var(--serif);transition:color .2s}
.dr-ft{margin-top:auto;padding-top:26px}
.dr-ft p{margin:14px 0 0;font-size:14.5px;color:var(--soft);text-align:center}
.srch{position:fixed;inset:0 0 auto 0;margin:0;width:100%;max-height:100dvh;background:#fff;transform:translateY(-102%);transition:transform .25s var(--ease),overlay .25s allow-discrete,display .25s allow-discrete}
.srch[open]{transform:none;transition-duration:.4s}
@starting-style{.srch[open]{transform:translateY(-102%)}}
.sr-in{max-width:760px;margin:0 auto;padding:14px 18px 26px}
.sr-bar{display:flex;align-items:center;gap:8px;border-bottom:1.5px solid var(--ink)}
.sr-bar input{flex:1;min-width:0;border:0;outline:0;background:transparent;font:400 20px/1.3 var(--sans);padding:14px 0;color:var(--ink)}
.sr-bar input::placeholder{color:#7b857f}
.sr-bar input::-webkit-search-cancel-button{display:none}
.sr-list{margin:10px 0 0;padding:0;list-style:none;max-height:min(62dvh,520px);overflow-y:auto;overscroll-behavior:contain}
.sr-list a{display:flex;align-items:center;gap:14px;padding:10px 0;border-bottom:1px solid var(--line);text-decoration:none;color:var(--ink)}
.sr-list img{width:56px;height:56px;object-fit:cover;border-radius:var(--r);background:var(--stone)}
.sr-list b{display:block;font-weight:500;line-height:1.3}
.sr-list small{color:var(--soft);font-size:14px}
.sr-none{padding:18px 0 4px;color:var(--soft)}

/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:12px 26px;border-radius:var(--r);font:600 16px/1.2 var(--sans);letter-spacing:.005em;text-decoration:none;border:0;cursor:pointer;transition:background-color .25s,color .25s,box-shadow .25s}
.btn .ar{transition:transform .4s var(--ease)}
.btn.pri{background:var(--green);color:#fff}
.btn.line{background:transparent;color:var(--green);box-shadow:inset 0 0 0 1px var(--green)}
.btn.inv{background:#fff;color:var(--green)}
.btn.ghost{background:transparent;color:#fff;box-shadow:inset 0 0 0 1px rgba(255,255,255,.75)}
.btn.wide{width:100%}
.row{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.lnk{display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:16px;color:var(--green);text-decoration:none;padding:6px 0;background:linear-gradient(currentColor,currentColor) left bottom/100% 1px no-repeat}
.lnk .ar{transition:transform .4s var(--ease)}
.tag{position:absolute;z-index:2;left:8px;bottom:8px;background:rgba(255,255,255,.94);color:var(--ink);font:600 11.5px/1 var(--sans);letter-spacing:.02em;padding:5px 7px;border-radius:2px}

.terms{max-width:46em}.terms h1{margin-bottom:10px}.terms h2{margin:30px 0 8px}.terms ol{padding-left:1.3em;margin:0}.terms li{margin:0 0 10px;line-height:1.55}.terms .row{margin-top:26px}
/* sections */
.sec{padding:64px 0 0}
@media(min-width:900px){.sec{padding-top:96px}}
.hdr{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:10px 32px;margin-bottom:26px}
.hdr p{margin:10px 0 0;color:var(--soft);max-width:36em}
.band{margin-top:64px;padding:64px 0}
@media(min-width:900px){.band{margin-top:96px;padding:96px 0}}
.band.stone{background:var(--stone)}
.band.green{background:var(--green);color:#e3ece6}
.band.green h2{color:#fff}
.band.green .lead,.band.green .steps span{color:#cfdcd3}
.band.green .steps,.band.green .steps li{border-color:rgba(255,255,255,.18)}
.band.green .steps li::before{color:var(--gold)}
.band.stone .steps,.band.stone .steps li,.band.stone .facts,.band.stone .facts li{border-color:#d9d4c8}

/* product grid */
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:30px 12px}
@media(min-width:760px){.grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:56px 28px}}
.grid.four{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:760px){.grid.four{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(min-width:900px){.grid.four{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:759px){.grid.more3 .p:nth-child(3){display:none}}
.p{text-decoration:none;color:var(--ink);display:block}
.p[hidden]{display:none}
.p .ph{position:relative;aspect-ratio:1/1;overflow:hidden;background:var(--stone);border-radius:var(--r)}
.p .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:opacity .2s,transform .2s var(--ease)}
.p .ph .u{opacity:0}
.nopic{display:flex;align-items:center;justify-content:center;text-align:center;aspect-ratio:1/1;padding:14px;background:var(--stone);color:var(--soft);border-radius:var(--r);font-size:14px;line-height:1.45;text-wrap:balance}
.p .ph .nopic{position:absolute;inset:0}
.gal .nopic{width:100%;font-size:17px}
@media(max-width:959px){.gal .nopic{aspect-ratio:3/2}}
.p:focus-visible .ph img{transform:scale(1.04)}
.p:focus-visible .ph .u{opacity:1}
@media(hover:none){.p .ph .u{display:none}}
.p h3{font:500 16.5px/1.3 var(--sans);letter-spacing:0;margin:13px 0 1px}
.p .sh{color:var(--soft);font-size:14px;line-height:1.35;margin:0}
.p .pr{font-weight:600;font-size:17px;margin:5px 0 0;color:var(--green);font-variant-numeric:tabular-nums lining-nums}
.p .pr span{font-weight:400;color:var(--soft);font-size:14px}
.p .pr.bo{font-size:15px}
.p.cc{display:flex;flex-direction:column}
.p.cc h3{font:500 16px/1.3 var(--sans);margin:10px 0 3px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.p.cc .sh{font-size:12.5px;line-height:1.4;letter-spacing:.01em;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.p.cc .sh{margin-bottom:10px}
.p.cc .pr{margin:auto 0 0;min-height:32px;display:flex;align-items:center;font-size:17px}
.p.cc .pr.ask{cursor:pointer;align-self:flex-start;max-width:100%;height:32px;padding:0 10px;border:1px solid var(--green);border-radius:var(--r);font:600 12.5px/1 var(--sans);letter-spacing:0;color:var(--green);white-space:nowrap;box-sizing:border-box}
.p.cc .pr.ask span{font:inherit;color:inherit}
.p.cc .pr:not(.ask) span{margin-left:.3em}
.p.cc .pr.ask svg{flex:none}
.grid:has(> .p.cc){row-gap:22px}
@media(min-width:760px){.p h3{font-size:18px;margin-top:16px}.p .sh{font-size:15px}.p .pr{font-size:18px}.p.cc h3{font-size:17px;margin-top:12px}.p.cc .sh{font-size:13px}.p.cc .pr{font-size:18px}.p.cc .pr.ask{font-size:13px;padding:0 12px}.grid:has(> .p.cc){row-gap:24px}}

/* split blocks */
.split{display:grid;gap:30px}
@media(min-width:900px){.split{grid-template-columns:1fr 1fr;gap:72px;align-items:center}.split.rev>:first-child{order:2}}
.split .lead{margin:14px 0 0;max-width:32em;color:var(--soft)}
.fig{position:relative;overflow:hidden;border-radius:var(--r)}
.fig img{width:100%;aspect-ratio:1/1;object-fit:cover}
.steps{list-style:none;margin:28px 0 0;padding:0;border-top:1px solid var(--line);counter-reset:s}
.steps li{counter-increment:s;display:grid;grid-template-columns:46px 1fr;gap:0 8px;padding:17px 0;border-bottom:1px solid var(--line)}
.steps li::before{content:counter(s);grid-row:span 2;font:600 20px/1.3 var(--sans);color:var(--brass)}
.steps b{font-weight:600}
.steps span{color:var(--soft);font-size:16px}
.facts{margin:0;padding:0;list-style:none;border-top:1px solid var(--line)}
.facts li{display:grid;grid-template-columns:8.2em 1fr;gap:12px;padding:13px 0;border-bottom:1px solid var(--line);font-size:16px}
.facts b{font-weight:500;color:var(--soft)}

/* the six kinds on the home page: plain picture, name, count */
.cats{display:grid;grid-template-columns:1fr 1fr;gap:24px 12px}
@media(min-width:760px){.cats{grid-template-columns:repeat(3,1fr);gap:40px 28px}}
.ct{display:block;color:var(--ink);text-decoration:none}
.ct img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:var(--r);background:var(--stone)}
.ct b{display:block;margin-top:10px;font-weight:600;font-size:17px;line-height:1.3}
.ct span{color:var(--soft);font-size:14.5px}
.ct:active img{opacity:.85}

/* questions */
.faq{border-top:1px solid var(--line)}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:17px 0;cursor:pointer;list-style:none;font:600 17px/1.35 var(--sans);transition:color .2s}
.faq summary::-webkit-details-marker{display:none}
.faq .pl{flex:none;transition:transform .3s var(--ease)}
.faq details[open] .pl{transform:rotate(135deg)}
.faq details p{margin:0;padding:0 44px 22px 0;color:var(--soft);max-width:44em}
.faq details::details-content{block-size:0;overflow:hidden;transition:block-size .3s var(--ease),content-visibility .3s allow-discrete}
.faq details[open]::details-content{block-size:auto}

/* product page */
.crumb{font-size:14.5px;color:var(--soft);padding:16px 0 12px}
.crumb a{color:var(--soft);text-decoration:none;display:inline-block;padding:8px 0}
.pd{display:grid;gap:24px}
@media(min-width:960px){.pd{grid-template-columns:1.2fr 1fr;gap:72px;align-items:start}.buy{position:sticky;top:150px}}
/* phone: name and price above the picture, so the bottom bar never covers them on the first screen */
@media(max-width:959px){.pd{row-gap:0;grid-template-columns:minmax(0,1fr)}.buy{display:contents}.buy>h1,.buy>.pr{order:-1}.buy>.pr{margin:8px 0 0}.pd>.galw{margin:16px 0 0}.buy>.lnk{justify-self:start}}
.gal{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 -18px;padding:0 18px;scrollbar-width:none}
.gal::-webkit-scrollbar{display:none}
.gal figure{flex:0 0 100%;scroll-snap-align:center;margin:0;position:relative}
.gal img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:var(--r);background:var(--stone)}
.galw{min-width:0}
.galp{display:none}
@supports (animation-timeline:scroll()){@media(max-width:959px){
 .galw{timeline-scope:--gal}
 .gal{scroll-timeline:--gal x}
 .galp{display:block;height:2px;margin-top:12px;background:var(--line)}
 .galp i{display:block;height:100%;background:var(--green);transform-origin:left;animation:galp linear both;animation-timeline:--gal}
}}
@keyframes galp{from{transform:scaleX(calc(1/var(--n)))}to{transform:scaleX(1)}}
.gal figcaption{position:absolute;left:8px;bottom:8px;background:rgba(255,255,255,.94);font:600 11.5px/1 var(--sans);padding:5px 7px;border-radius:2px}
.gal{margin:0;padding:0;gap:0;scroll-padding-inline:0}
.stage{position:relative}
.gnav{position:absolute;top:50%;transform:translateY(-50%);width:40px;height:40px;border-radius:50%;border:0;background:rgba(255,255,255,.9);color:var(--ink);font:400 26px/1 var(--sans);display:grid;place-items:center;cursor:pointer;box-shadow:0 1px 4px rgba(0,0,0,.15);z-index:2}
.gnav:focus-visible,.th:focus-visible{outline:2px solid var(--green);outline-offset:2px}
.gprev{left:10px}.gnext{right:10px}
.gnav[disabled]{opacity:.35;cursor:default}
.thumbs{display:flex;gap:8px;overflow-x:auto;margin-top:10px;padding:2px;scrollbar-width:none}
.thumbs::-webkit-scrollbar{display:none}
.th{flex:0 0 64px;height:64px;padding:0;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:var(--stone);cursor:pointer}
.th img{width:100%;height:100%;object-fit:cover;display:block;mix-blend-mode:multiply}
.th.on{border:2px solid var(--green)}
.galw.has-th .galp{display:none!important}
@media(min-width:960px){.th{flex-basis:76px;height:76px}}
.buy .pr{font-size:25px;font-weight:600;margin:14px 0 0;color:var(--green);font-variant-numeric:tabular-nums lining-nums}
.buy .pr span{font-size:15px;font-weight:400;color:var(--soft)}
.buy .pr.bo{font-size:20px}
.buy .note{font-size:15px;color:var(--soft);margin:6px 0 0}
.buy .ob .pr span{font-size:15px;font-weight:400;color:var(--soft)}.obp{list-style:none;margin:10px 0 4px;padding:0}.obp li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px;padding:8px 0;border-top:1px solid var(--line);font-size:16px}.obp li:last-child{border-bottom:1px solid var(--line)}.obp span{color:var(--soft)}.buy .ob .row{margin-top:16px}
.buy .lede{margin:22px 0 0}
.buy .uses{margin:10px 0 0;color:var(--soft)}
.buy .facts{margin-top:24px}
.buy .more-l{margin-top:20px}
.stick{position:fixed;left:0;right:0;bottom:0;z-index:15;background:#fff;border-top:1px solid var(--line);padding:10px 18px calc(10px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:14px}
.stick b{font-size:18px;font-weight:600;color:var(--green);white-space:nowrap;font-variant-numeric:tabular-nums}
.stick .btn{flex:1;min-height:48px;padding:10px 14px}
@media(min-width:960px){.stick{display:none}}
@media(max-width:959px){body.has-stick{padding-bottom:calc(70px + env(safe-area-inset-bottom))}.buy .btn.pri.wide{display:none}body.has-stick .fab{display:none}}

/* bulk page hero */
.bh{display:grid;gap:28px;padding-top:28px}
@media(min-width:900px){.bh{grid-template-columns:1fr 1.15fr;gap:72px;align-items:center;padding-top:56px}}
.bh p{color:var(--soft);font-size:18px;margin:16px 0 0;max-width:30em}
.bh .fig img{aspect-ratio:1200/744}

/* close + footer */
.end{text-align:center;padding:88px 0 0}
@media(min-width:900px){.end{padding-top:128px}}
.end p{color:var(--soft);margin:14px auto 0;max-width:30em}
.end .row{justify-content:center}
/* registered business: two certificate crops side by side, a thin border, tap to read */
.reg{display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:620px;align-items:start}
.cert{margin:0;padding:4px;background:var(--bg);border:1px solid var(--line);border-radius:var(--r)}
.cert a{display:block}
.cert img{display:block;width:100%;height:auto;aspect-ratio:900/414;object-fit:cover;object-position:top}  /* same height for both; the GST crop ends on a table line */
.cert+.cert img{object-fit:contain}
.regline{margin:22px 0 4px;max-width:36em}
#registered .lnk{display:inline-flex;align-items:center;min-height:44px}
.where{margin-top:18px}
.where iframe{display:block;width:100%;height:320px;border:0;border-radius:var(--r);background:var(--stone)}
@media(min-width:900px){.where iframe{height:420px}}
.ft{margin-top:88px;background:var(--green-d);color:#cfdcd3}
@media(min-width:900px){.ft{margin-top:128px}}
.ft .wrap{padding-top:52px;padding-bottom:40px;display:grid;gap:30px}
@media(min-width:760px){.ft .wrap{grid-template-columns:1.2fr 1.6fr 1fr;padding-top:72px;padding-bottom:48px}}
.fcols{display:grid;grid-template-columns:1fr 1fr;gap:0 16px;align-items:start}
.ft .fl{display:flex;align-items:center;gap:12px;color:#fff;text-decoration:none;margin-bottom:16px}
.ft .fl img{border-radius:8px}
.ft .fl b{font:400 34px/1 var(--serif)}
.ft h3{font:600 12.5px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:0 0 10px}
.ft p{margin:0;font-size:15.5px;max-width:28em}
.ft a.l{display:block;color:#fff;text-decoration:none;padding:9px 0;font-size:15.5px}
.ft .fine{grid-column:1/-1;max-width:none;border-top:1px solid rgba(255,255,255,.16);padding-top:20px;font-size:13.5px;color:#a9bbb0}
.fab{position:fixed;right:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:14;width:56px;height:56px;border-radius:50%;background:var(--green);color:#fff;display:grid;place-items:center;box-shadow:0 10px 26px -6px rgba(12,40,28,.5);transition:transform .4s var(--ease),background-color .2s}
.fab .i{width:27px;height:27px}

/* hover: only where a real pointer can hover (on a phone a tap leaves :hover stuck) */
@media(hover:hover) and (pointer:fine){
 .ib:hover{background:var(--mist);color:var(--green)}
 .hd-wa:hover{background:var(--green-d)}
 .tabs a:hover,.dr-nav a:hover,.faq summary:hover,.crumb a:hover,.sr-list a:hover b{color:var(--green)}
 .tabs a:hover::after{transform:scaleX(1)}
 .dr-nav a:hover .ar{transform:translateX(4px)}
 .btn:hover .ar,.lnk:hover .ar{transform:translateX(5px)}
 .btn.pri:hover{background:var(--green-d)}
 .btn.line:hover{background:var(--green);color:#fff}
 .btn.inv:hover{background:var(--gold);color:var(--green-d)}
 .btn.ghost:hover{background:#fff;color:var(--green)}
 .p:hover .ph img{transform:scale(1.04)}
 .p:hover .ph .u{opacity:1}
 .ft a.l:hover{color:var(--gold)}
 .fab:hover{background:var(--green-d);transform:scale(1.06)}
}

/* small fixes */
@media(min-width:900px){a.fab{display:none}}
.band.green :focus-visible,.ft :focus-visible{outline-color:#fff}
.crumb a{padding:12px 0}.lnk{min-height:44px}.ft a.l{padding:10px 0}
@media(min-width:900px){.hd-wa{min-height:44px}}
.fab{box-shadow:0 0 0 1.5px rgba(255,255,255,.5),0 10px 26px -6px rgba(12,40,28,.5);transition:transform .3s var(--ease),opacity .3s,background-color .2s}
.fab.off{transform:scale(.6);opacity:0;pointer-events:none}
@media(max-width:400px){.fab{width:50px;height:50px;right:12px}.fab .i{width:25px;height:25px}}
/* press: every tap gets an answer */
a,button,summary{touch-action:manipulation}
button,.btn,.fab{-webkit-user-select:none;user-select:none}
.btn{transition:background-color .2s,color .2s,box-shadow .2s,transform .16s var(--ease)}
.btn:active{transform:scale(.97)}
.p .ph{transition:transform .16s var(--ease)}
.p:active .ph{transform:scale(.98)}
.ib{transition:background-color .2s,color .2s,transform .16s var(--ease)}
.ib:active,.fab:active{transform:scale(.92)}
.tabs a:active{color:var(--green)}
.sr-list a:active,.faq summary:active,.lnk:active,.ft a.l:active,.crumb a:active{opacity:.6}
/* one backdrop for the catalogue */
.p .ph img:first-child,.gal img,.sr-list img,.ct img{mix-blend-mode:multiply}
.gal figure{border-radius:var(--r);overflow:hidden;background:var(--stone)}
.gal img{background:none}
.hd-wa{border-radius:var(--r)}
.tag,.gal figcaption{font-size:12.5px}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}
}

/* [12] designs.html: made-on-order designs */
.mh{padding-top:28px}
.mh>p{color:var(--soft);font-size:18px;margin:14px 0 0;max-width:34em}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin:24px -18px 0;padding:0 18px 2px}
.chips::-webkit-scrollbar{display:none}
.chips a{flex:none;padding:9px 14px;border:1px solid var(--line);border-radius:var(--r);color:var(--ink);text-decoration:none;font-size:15px;font-weight:500;background:#fff;transition:border-color .2s,color .2s}
.chips a span{color:var(--soft);font-weight:400;margin-left:4px}
.chips a:active{border-color:var(--green);color:var(--green)}
@media(hover:hover) and (pointer:fine){.chips a:hover{border-color:var(--green);color:var(--green)}}
@media(min-width:900px){.mh{padding-top:56px}.chips{flex-wrap:wrap;margin:28px 0 0;padding:0}}
.mto-l{margin:30px 0 0}
.mto{scroll-margin-top:110px}.mto .p{scroll-margin-top:130px}
.mto .p:target .ph{outline:2px solid var(--green);outline-offset:3px}
/* ---- home ---- */
.more-w{margin:28px 0 0;text-align:center}.more-w[hidden]{display:none}.more-w .btn{min-width:min(100%,330px)}
.fig.eng{background:var(--stone)}.fig.eng img{mix-blend-mode:multiply}
/* show all: site.js adds .cut; without JavaScript every card is visible */
.cut.c8 .grid>.p:nth-child(n+9),.cut.c24 .grid>.p:nth-child(n+25){display:none}
.anc{display:block;scroll-margin-top:130px}
/* home hero: one still photo. Phone: photo, then text on white. Desktop: text left, photo right */
.hero{display:grid;gap:20px;padding-top:0}
.hero figure{margin:0 -18px;order:-1}
.hero img{width:100%;aspect-ratio:4/3;object-fit:cover}
.hero figcaption,.shots figcaption{margin-top:6px;font-size:13px;line-height:1.4;color:var(--soft)}
.hero figcaption{padding:0 18px}
.hero p{margin:12px 0 0;max-width:30em;color:var(--soft);font-size:17.5px}
.hero .row{margin-top:20px}
@media(min-width:760px){.hero figure{margin:0 -36px}.hero figcaption{padding:0 36px}}
@media(min-width:900px){.hero{grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:56px;align-items:center;padding-top:48px}
 .hero figure{margin:0;order:1}.hero figcaption{padding:0}.hero img{aspect-ratio:3/2;border-radius:var(--r)}}
/* bulk facts on the home page */
.terms-t{width:100%;border-collapse:collapse;border-top:1px solid var(--line);font-size:16px;text-align:left}
.terms-t th,.terms-t td{padding:12px 0;border-bottom:1px solid var(--line);vertical-align:top}
.terms-t th{width:8.2em;padding-right:12px;font-weight:500;color:var(--soft);text-align:left}
/* the workshop: plain paragraphs, then the silent clip and two real photos in equal boxes */
.wst{max-width:40em}.wst p{margin:12px 0 0}
.shots{display:grid;gap:20px;margin-top:28px}
.shots figure{margin:0}
.shots img,.shots video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:var(--r);background:var(--stone)}
/* three equal boxes in a row: the 720p clip stays sharp at this size */
@media(min-width:700px){.shots{grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
@media(min-width:900px){.shots{gap:20px}}
.ws-media{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:28px}
.ws-media figure{margin:0;border-radius:var(--r);overflow:hidden;background:var(--stone);aspect-ratio:4/3}
.ws-media img{display:block;width:100%;height:100%;object-fit:cover}
@media(min-width:900px){.ws-media{grid-template-columns:repeat(3,1fr);gap:16px}}
/* icons: one weight everywhere in the header and the drawer */
.hd .ib svg,.drawer .ib svg{width:23px;height:23px;stroke-width:1.5}
.menu svg path{transform-box:fill-box;transform-origin:left center;transition:transform .3s var(--ease)}
.menu svg path:nth-child(3){transform:scaleX(.62)}
.menu[aria-expanded=true] svg path:nth-child(3){transform:none}
.dr-nav a{justify-content:flex-start;gap:14px}
.dr-nav a>span{flex:1;min-width:0}
.dr-nav .di{flex:none;color:var(--green);transition:transform .3s var(--ease)}
.dr-nav .ar{flex:none;width:17px;height:17px;color:var(--soft);transition:transform .3s var(--ease)}
.dr-in{padding:0 0 calc(20px + env(safe-area-inset-bottom))}
.dm-hd{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;height:64px;padding:0 12px;border-bottom:1px solid var(--line)}
.dm-l{display:flex;align-items:center;gap:2px}
.dm-hd .ib{margin:0}
.dm-logo b{font-size:25px}.dm-logo small{font-size:9px;margin-top:3px}
.dm{position:relative;flex:1;overflow:hidden}
.dm .pane{position:absolute;inset:0;overflow-y:auto;overscroll-behavior:contain;padding:10px 0;background:#fff;transition:transform .32s var(--ease),opacity .32s var(--ease)}
.dm .sub{transform:translateX(100%);padding-top:0}
.dm.on .p0{transform:translateX(-28%);opacity:0}
.dm .sub.on{transform:none}
.dm a,.dm-back{display:flex;align-items:center;justify-content:space-between;width:100%;min-height:58px;padding:0 24px;border:0;background:none;color:var(--ink);text-decoration:none;font:400 18.5px/1.3 var(--sans);letter-spacing:.015em;text-align:left;cursor:pointer}
.dm .ta{flex:none;width:20px;height:20px;color:var(--ink);opacity:.75}
.dm-back{justify-content:flex-start;gap:12px;min-height:52px;margin-bottom:6px;background:var(--stone);color:var(--soft);font-size:16.5px}
.dm-back .tb{flex:none}
.dm a:active,.dm-back:active{background:var(--stone)}
@media(hover:hover) and (pointer:fine){.dm a:hover{color:var(--green)}}
.dm a:focus-visible,.dm-back:focus-visible{outline:2px solid var(--green);outline-offset:-4px}
@media(prefers-reduced-motion:reduce){.dm .pane{transition:none}}
.tg{display:contents}
.tm{display:none}
.hchips{margin-top:34px}
.chips a[aria-current]{border-color:var(--green);color:var(--green)}
@media(min-width:900px) and (hover:hover){
 .tabs nav{overflow:visible}
 .tg{display:block;position:relative}
 .tm{display:none;position:absolute;left:0;top:100%;z-index:30;min-width:230px;background:#fff;border:1px solid var(--line);box-shadow:0 18px 40px -22px rgba(20,54,41,.55);padding:8px 0}
 .tg:hover .tm,.tg:focus-within .tm{display:block}
 .tm a{display:flex;justify-content:space-between;gap:20px;padding:10px 18px;font-size:15px}
 .tm a::after{display:none}
 .tm a i{font-style:normal;color:var(--soft);font-weight:400}
 .tm a:first-child{font-weight:600;color:var(--green)}
}
.dr-nav a:active .di{transform:scale(.86)}
.dr-nav a:active .ar{transform:translateX(4px)}
@media(hover:hover) and (pointer:fine){.menu:hover svg path:nth-child(3){transform:none}.dr-nav a:hover .di{transform:translateY(-2px)}}
/* the drawer deals its rows in behind the panel: one short wave, gaps closing; the WhatsApp button only fades */
@media(prefers-reduced-motion:no-preference){
 .drawer[open] .dm .p0>a{animation:drin .5s var(--ease) var(--d,0ms) backwards}
}
@keyframes drin{from{opacity:0;transform:translateX(-18px)}}
@keyframes drfade{from{opacity:0}}
/* My list: pick many designs, send one WhatsApp or mail. site.js adds all of it; without script or storage nothing shows */
.wkl-add{display:flex;align-items:center;justify-content:center;width:100%;min-height:44px;margin:8px 0 0;padding:8px 10px;border:0;border-radius:var(--r);background:transparent;box-shadow:inset 0 0 0 1px var(--green);color:var(--green);font:600 14px/1.2 var(--sans);cursor:pointer}
.wkl-add[aria-pressed=true]{background:var(--green);color:#fff}
.buy .wkl-add{min-height:52px;margin:10px 0 0;font-size:16px}
.wkl-bar{position:fixed;left:0;right:0;bottom:0;z-index:16;background:#fff;border-top:1px solid var(--line);padding:8px 18px calc(8px + env(safe-area-inset-bottom))}
.wkl-bar .btn{width:100%;max-width:420px;margin:0 auto;display:flex;min-height:46px;padding:8px 14px}
.wkl{width:100%;max-width:560px;max-height:92vh;max-height:92dvh;padding:0;border:0;border-radius:var(--r);color:var(--ink);background:#fff}
.wkl{scroll-padding:60px 0 84px}
.wkl::backdrop{background:rgba(12,30,22,.45)}
.wkl-in{padding:0 18px calc(20px + env(safe-area-inset-bottom))}
.wkl-hd{position:sticky;top:0;z-index:1;display:flex;align-items:center;justify-content:space-between;background:#fff;border-bottom:1px solid var(--line);padding:8px 0}
.wkl-hd h2{font-size:22px}
.wkl ul{list-style:none;margin:0;padding:0}
.wkl li{display:grid;grid-template-columns:56px minmax(0,1fr);gap:4px 12px;padding:12px 0;border-bottom:1px solid var(--line)}
.wkl li img{width:56px;height:56px;object-fit:cover;border-radius:var(--r);background:var(--stone);grid-row:span 2}
.wkl li a{color:var(--ink);text-decoration:none;font-size:15px;line-height:1.35}
.wkl li a small{display:block;color:var(--soft);font-size:13px}
.wkl-q{display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:14px;color:var(--soft)}
.wkl input{font:400 16px/1.2 var(--sans);color:var(--ink);border:1px solid var(--line);border-radius:var(--r);min-height:44px;padding:6px 10px;background:#fff}
.wkl-q{flex-wrap:wrap}
.wkl-q input{width:88px;margin-left:8px}
.wkl-min{width:100%;font-size:13px}
.wkl-x{border:0;background:none;color:var(--soft);min-height:44px;padding:0 4px;text-decoration:underline;cursor:pointer;font-size:14px}
.wkl-city{display:block;margin:12px 0 0;font-size:14px;color:var(--soft)}
.wkl-city input{display:block;width:100%;margin-top:4px}
.wkl-ft{position:sticky;bottom:0;display:grid;grid-template-columns:3fr 2fr;gap:8px;margin:14px -18px 0;padding:10px 18px;background:#fff;border-top:1px solid var(--line)}
.wkl-ft .btn{width:100%;min-height:48px;padding:8px 6px;gap:6px;font-size:15px}
.wkl-note{margin:12px 0 0;font-size:13px;color:var(--soft)}
"""

JS = r"""
(function(){
  var d=document,rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s,r){return (r||d).querySelector(s)}
  function $$(s,r){return Array.prototype.slice.call((r||d).querySelectorAll(s))}

  /* header: shadow + tabs tuck away on the way down */
  var hd=$('.hd'),ly=scrollY,run=0,quiet=0; /* quiet: our own jumps (chips, drawer) never tuck the chip row */
  if(hd)addEventListener('scroll',function(){var y=scrollY,dy=y-ly;ly=y;
    if(Date.now()<quiet){run=0;hd.classList.remove('min');hd.classList.toggle('sc',y>8);return}
    run=(dy>0)===(run>0)?run+dy:dy; /* distance covered in the current direction */
    if(y<=220||run<-24)hd.classList.remove('min');else if(run>48)hd.classList.add('min');
    hd.classList.toggle('sc',y>8)},{passive:true});

  d.addEventListener('touchstart',function(){},{passive:true}); /* lets :active work on iOS */

  /* menu and search */
  function dlg(btn,id,onopen){var b=$(btn),g=d.getElementById(id);if(!b||!g||!g.showModal)return;
    b.addEventListener('click',function(){g.showModal();b.setAttribute('aria-expanded','true');if(onopen)onopen(g)});
    g.addEventListener('close',function(){b.setAttribute('aria-expanded','false')});
    g.addEventListener('click',function(ev){if(ev.target===g||ev.target.closest('[data-close]')||ev.target.closest('a'))g.close()});}
  dlg('.menu','drawer',function(g){var m=$('.dm',g);if(!m)return;m.classList.remove('on');$$('.dm .sub',g).forEach(function(p){p.classList.remove('on');p.inert=true});$('.p0',g).inert=false});
  $$('.dm [data-pane]').forEach(function(a){a.addEventListener('click',function(ev){var p=d.getElementById(a.dataset.pane),m=a.closest('.dm');if(!p)return;
    ev.preventDefault();ev.stopPropagation();m.classList.add('on');p.classList.add('on');p.inert=false;$('.p0',m).inert=true;p.scrollTop=0;var f=$('.dm-back',p);if(f)f.focus({preventScroll:true})})});
  $$('.dm-back').forEach(function(bk){bk.addEventListener('click',function(ev){ev.stopPropagation();var p=bk.closest('.pane'),m=bk.closest('.dm');
    m.classList.remove('on');p.classList.remove('on');p.inert=true;var t=$('.p0',m);t.inert=false;var a=$('[data-pane="'+p.id+'"]',t);if(a)a.focus({preventScroll:true})})});
  /* the search list is one file for all pages, fetched when search is first opened */
  var sd=d.getElementById('srch'),items=null,busy=0,list=$('.sr-list'),inp=$('.sr-bar input'),none=$('.sr-none');
  function say(t){if(none&&none.firstChild)none.firstChild.textContent=t}
  function load(){if(busy||!sd)return;busy=1;
    fetch(sd.getAttribute('data-sx')).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){items=j;say('Nothing by that name. ');render(inp?inp.value:'')})
    .catch(function(){busy=0;say('Search could not load. ');if(none)none.hidden=false});}
  function render(q){if(!list)return;q=(q||'').trim().toLowerCase();list.textContent='';var n=0;
    if(!items){if(none)none.hidden=true;load();return}
    items.forEach(function(it){if(q&&(it.n+' '+it.s).toLowerCase().indexOf(q)<0)return;n++;
      var li=d.createElement('li'),a=d.createElement('a'),im=d.createElement('img'),sp=d.createElement('span'),b=d.createElement('b'),sm=d.createElement('small');
      a.href=it.u;im.src=it.i;im.alt='';im.width=56;im.height=56;im.loading='lazy';b.textContent=it.n;sm.textContent=it.s;
      sp.appendChild(b);sp.appendChild(sm);a.appendChild(im);a.appendChild(sp);li.appendChild(a);list.appendChild(li)});
    if(none)none.hidden=n>0;}
  dlg('.search','srch',function(){render('');if(inp){inp.value='';inp.focus()}});
  var hb=$('.hd-sb input'),sg=d.getElementById('srch');
  if(hb&&sg&&sg.showModal){var go=function(){if(sg.open)return;var v=hb.value;sg.showModal();render(v);if(inp){inp.value=v;inp.focus()}hb.value=''};hb.addEventListener('focus',go);hb.addEventListener('input',go)}
  if(inp){inp.addEventListener('input',function(){render(inp.value)});inp.addEventListener('keydown',function(ev){if(ev.key==='Escape'){ev.preventDefault();d.getElementById('srch').close()}})}

  /* long lists: the first 8 or 24 of a group, then a "Show all" button. Without this script every card is visible */
  var boxes=$$('[data-more]');
  function openBox(box,keep){box.classList.remove('cut');var w=$('.more-w',box);if(w)w.hidden=true;
    if(keep!==false){try{var st=history.state||{},o=st.open||[];if(o.indexOf(box.id)<0)o.push(box.id);history.replaceState({open:o},'')}catch(_){}}}
  boxes.forEach(function(box){var w=$('.more-w',box);if(!w)return;box.classList.add('cut');w.hidden=false;
    $('button',w).addEventListener('click',function(){var first=$$('.grid>.p',box)[+box.dataset.more];openBox(box);if(first)first.focus({preventScroll:true})})});
  try{((history.state||{}).open||[]).forEach(function(id){var b=d.getElementById(id);if(b)openBox(b,false)})}catch(_){}
  /* a link to #UZ-002 or to an older group name (#g-...) still lands on the right piece */
  function toHash(){var id='';try{id=decodeURIComponent(location.hash.slice(1))}catch(_){}
    var t=id&&d.getElementById(id);if(!t||!boxes.length)return;
    if(t.dataset.go)t=d.getElementById(t.dataset.go)||t;
    var box=t.closest('[data-more]');if(box&&box.classList.contains('cut')&&!t.offsetParent)openBox(box);
    requestAnimationFrame(function(){t.scrollIntoView({block:'start',behavior:'instant'})})}
  if(boxes.length){addEventListener('hashchange',toHash);if(location.hash)addEventListener('load',toHash);toHash()}

  /* the workshop clip (silent) plays only while it is on screen */
  var wc=$('[data-ws-clip]');
  if(wc&&!rm&&'IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){var p=wc.play();if(p&&p.catch)p.catch(function(){})}else wc.pause()})},{threshold:.4}).observe(wc)}

  /* the floating WhatsApp button steps aside where a WhatsApp button is already on screen */
  var fab=$('.fab');
  if(fab&&'IntersectionObserver' in window){var near=[],fo=new IntersectionObserver(function(es){es.forEach(function(en){var i=near.indexOf(en.target);
      if(en.isIntersecting&&i<0)near.push(en.target);else if(!en.isIntersecting&&i>=0)near.splice(i,1)});fab.classList.toggle('off',near.length>0)});
    $$('.end,.ft').forEach(function(x){fo.observe(x)});}

  /* product gallery: arrows + small pictures */
  $$('.galw.has-th').forEach(function(w){var g=$('.gal',w),th=$$('.th',w),pv=$('.gprev',w),nx=$('.gnext',w),n=th.length,cur=0,lock=0;
    function show(i,smooth){i=Math.max(0,Math.min(n-1,i));lock=Date.now()+700;mark(i);g.scrollTo({left:i*g.clientWidth,behavior:(smooth&&!rm)?'smooth':'auto'})}
    function mark(i){if(i===cur)return;cur=i;th.forEach(function(t,j){t.classList.toggle('on',j===i);if(j===i)t.setAttribute('aria-current','true');else t.removeAttribute('aria-current')});
      pv.disabled=i===0;nx.disabled=i===n-1;var t=th[i];if(t&&t.scrollIntoView)t.scrollIntoView({block:'nearest',inline:'nearest'})}
    th.forEach(function(t,j){t.addEventListener('click',function(){show(j,true)})});
    pv.addEventListener('click',function(){show(cur-1,true)});nx.addEventListener('click',function(){show(cur+1,true)});
    var tk;g.addEventListener('scroll',function(){clearTimeout(tk);tk=setTimeout(function(){if(Date.now()<lock)return;mark(Math.round(g.scrollLeft/Math.max(1,g.clientWidth)))},80)},{passive:true});
    w.addEventListener('keydown',function(ev){if(ev.key==='ArrowRight'){show(cur+1,true)}else if(ev.key==='ArrowLeft'){show(cur-1,true)}});
  });

  /* a card's "Price on WhatsApp" button opens WhatsApp with that design; the rest of the card still opens its page */
  $$('a.p .pr.ask').forEach(function(b){var a=b.closest('a.p'),h=$('h3',a);if(!h)return;
    var m=/(?:^|\/)design-([a-z0-9-]+)\.html/.exec(a.getAttribute('href')||''),name=h.textContent.trim();
    var what=m?'design '+m[1].toUpperCase()+': '+name:name;
    b.setAttribute('role','link');b.setAttribute('tabindex','0');b.setAttribute('aria-label','Ask the price of '+what+' on WhatsApp');
    function go(ev){ev.preventDefault();ev.stopPropagation();
      var w=d.createElement('a');w.href='https://wa.me/__WA__?text='+encodeURIComponent('Hello Woodkari, please send me the price of '+what+'.\nQuantity:\nMy city and PIN code: ');
      w.hidden=true;d.body.appendChild(w);w.click();w.parentNode.removeChild(w)} /* a real link, so the click is counted like any WhatsApp link */
    b.addEventListener('click',go);
    b.addEventListener('keydown',function(ev){if(ev.key==='Enter')go(ev)})});

  /* My list: shortlist of designs kept in this browser; one WhatsApp or mail message with codes, names, pieces and city */
  (function(){
    var KEY='wk_list',MAX=40,DEF=25,MINS=__MINS__,store; /* MINS: designs whose page states another minimum or counts sets */
    try{store=window.localStorage;store.setItem(KEY+'_t','1');store.removeItem(KEY+'_t')}catch(_){return} /* storage blocked: the page stays as it is */
    if(!window.HTMLDialogElement)return;
    function min(c){return MINS[c]?MINS[c][0]:DEF}
    function low(c){return min(c)===DEF?10:min(c)} /* a first order of 10 pieces of one design works */
    function unit(c){return MINS[c]?MINS[c][1]:'pieces'}
    function qty(c,v){v=parseInt(v,10);return v>=low(c)?v:min(c)} /* never below the design's own minimum */
    function load(){var o={items:[],city:''};try{var j=JSON.parse(store.getItem(KEY)||'{}');
        o.items=(j.items||[]).filter(function(x){return x&&typeof x.c==='string'&&typeof x.n==='string'});o.city=String(j.city||'');
        o.items.forEach(function(x){x.q=qty(x.c,x.q)})}catch(_){}return o}
    function save(o){try{store.setItem(KEY,JSON.stringify(o))}catch(_){}}
    function at(o,c){for(var i=0;i<o.items.length;i++)if(o.items[i].c===c)return i;return -1}
    function codeOf(href){var m=/(?:^|\/)design-([a-z0-9-]+)\.html/.exec(href||'');return m?m[1].toUpperCase():''}
    function el(t,cls,txt){var x=d.createElement(t);if(cls)x.className=cls;if(txt!=null)x.textContent=txt;return x}

    var picks=[];
    function addBtn(into,after,code,name,img){var b=el('button','wkl-add','Add to list');b.type='button';b.setAttribute('data-c',code);
      if(after)after.parentNode.insertBefore(b,after.nextSibling);else into.appendChild(b);
      b.addEventListener('click',function(ev){ev.preventDefault();ev.stopPropagation();var o=load(),i=at(o,code);
        if(i>=0)o.items.splice(i,1);else{if(o.items.length>=MAX){alert('Your list has '+MAX+' designs. Please send it first, then start a new one.');return}o.items.push({c:code,n:name,i:img,q:min(code)})}
        save(o);paint()});
      picks.push(b)}
    $$('a.p[href]').forEach(function(a){var c=codeOf(a.getAttribute('href')),h=$('h3',a),im=$('img',a);
      if(c&&h){addBtn(a,null,c,h.textContent.trim(),im?im.getAttribute('src'):'')}});
    var pc=codeOf(location.pathname),row=$('.buy .row'),h1=$('.buy h1'),gi=$('.gal img');
    if(pc&&row&&h1)addBtn(null,row,pc,h1.textContent.trim(),gi?gi.getAttribute('src').replace(/\.webp$/,'-600.webp'):'');

    var bar=el('div','wkl-bar');bar.hidden=true;
    var open=el('button','btn pri');open.type='button';bar.appendChild(open);d.body.appendChild(bar);
    var dg=el('dialog','wkl');dg.setAttribute('aria-label','My list');
    dg.innerHTML='<div class="wkl-in"><div class="wkl-hd"><h2>My list</h2><button type="button" class="wkl-x" data-shut>Close</button></div>'
      +'<label class="wkl-city">Your city<input type="text" autocomplete="address-level2" maxlength="60"></label>'
      +'<ul></ul>'
      +'<div class="wkl-ft"><a class="btn pri" data-wkl="wa">Send on WhatsApp</a><a class="btn line" data-wkl="mail">Send by mail</a></div>'
      +'<p class="wkl-note">We reply with the rate and the minimum number of pieces for each design. This list is saved only in this browser.</p>'
      +'<button type="button" class="wkl-x" data-clear>Clear list</button></div>';
    d.body.appendChild(dg);
    var ul=$('ul',dg),city=$('.wkl-city input',dg),wab=$('[data-wkl=wa]',dg),ml=$('[data-wkl=mail]',dg);

    function links(){var o=load(),ad=false;try{ad=sessionStorage.getItem('wkad')==='1'}catch(_){}
      var t=['Hello Woodkari, '+(ad?'I found you on Google. ':'')+'please send me the rate for these designs.'];
      o.items.forEach(function(x,i){t.push((i+1)+'. '+x.c+' '+x.n+' - '+x.q+' '+(x.q==1?unit(x.c).slice(0,-1):unit(x.c)))});
      t.push('City: '+o.city.trim());var body=t.join('\n');
      wab.href='https://wa.me/__WA__?text='+encodeURIComponent(body);
      ml.href='mailto:__MAIL__?subject='+encodeURIComponent('Rate for '+o.items.length+(o.items.length===1?' design':' designs'))+'&body='+encodeURIComponent(body.replace(/\n/g,'\r\n'))}

    function rows(){var o=load();ul.textContent='';
      o.items.forEach(function(x){var li=el('li'),im=el('img'),a=el('a',null,x.n),q=el('div','wkl-q'),u=unit(x.c),lb=el('label',null,u==='sets'?'Sets':'Pieces'),inp=el('input'),rm=el('button','wkl-x','Remove');
        im.src=x.i||'';im.alt='';a.href='design-'+x.c.toLowerCase()+'.html';a.appendChild(el('small',null,'Design '+x.c));
        inp.type='number';inp.min=low(x.c);inp.inputMode='numeric';inp.value=x.q;lb.appendChild(inp);rm.type='button';rm.setAttribute('aria-label','Remove design '+x.c);
        function set(v){var n=load(),i=at(n,x.c);if(i<0)return;n.items[i].q=v;save(n);links()}
        inp.addEventListener('input',function(){var v=parseInt(inp.value,10);if(v>=low(x.c))set(v)});
        inp.addEventListener('change',function(){var v=qty(x.c,inp.value);inp.value=v;set(v)});
        rm.addEventListener('click',function(){var n=load(),i=at(n,x.c);if(i>=0)n.items.splice(i,1);save(n);paint();rows();if(!n.items.length)dg.close()});
        q.appendChild(lb);q.appendChild(rm);if(min(x.c)>1)q.appendChild(el('small','wkl-min','Minimum '+min(x.c)+' '+u+(low(x.c)<min(x.c)?'; a first order of '+low(x.c)+' works':'')));li.appendChild(im);li.appendChild(a);li.appendChild(q);ul.appendChild(li)});
      city.value=o.city;links()}

    /* the bar sits above the price bar of a design page, and pushes the floating WhatsApp button up */
    function place(){var on=!bar.hidden,st=$('.stick'),sh=st?st.offsetHeight:0,f=$('.fab');
      bar.style.bottom=sh+'px';if(f)f.style.marginBottom=on?bar.offsetHeight+'px':'';
      d.body.style.paddingBottom=on?(sh+bar.offsetHeight)+'px':''}
    function paint(){var o=load(),n=o.items.length;
      picks.forEach(function(b){var on=at(o,b.getAttribute('data-c'))>=0;b.textContent=on?'Added (tap to remove)':'Add to list';b.setAttribute('aria-pressed',on?'true':'false')});
      open.textContent='My list ('+n+')';bar.hidden=!n;place()}

    open.addEventListener('click',function(){rows();dg.showModal()});
    dg.addEventListener('click',function(ev){if(ev.target===dg||ev.target.closest('[data-shut]'))dg.close()});
    $('[data-clear]',dg).addEventListener('click',function(){if(!confirm('Remove all designs from your list?'))return;var o=load();o.items=[];save(o);paint();dg.close()});
    city.addEventListener('input',function(){var o=load();o.city=city.value;save(o);links()});
    addEventListener('resize',place);
    addEventListener('pageshow',paint); /* back button: show what is in the list now */
    addEventListener('storage',function(ev){if(ev.key===KEY){paint();if(dg.open)rows()}});
    paint();
  })();
})();
"""
def wkl_mins():
    """"My list": designs whose page states a minimum other than "25 pieces", or a price per set. Furniture (chests,
    tables) has a one-piece price and starts at 1. All others start at 25 (a first order of 10 works)."""
    named = [(i["code"], i["name"]) for i in OW + NB] + [(c, n) for _, c, _, n in mto_items()]
    out = {c: [OW_BULK_FROM, "sets"] for c, n in named if "25 sets" in moq_line(n, c)}
    for it in LST:
        m = re.match(r"\s*(\d+)\s+(pieces|sets)", it["moq"])
        if m and (m.group(1), m.group(2)) != ("25", "pieces"):
            out[it["code"]] = [int(m.group(1)), m.group(2)]
    for it in OW:
        if it.get("unit") == "set":
            out[it["code"]] = [OW_BULK_FROM, "sets"]
    for gid, pre, _, _, items in MTO:
        if gid in ("chests", "tables"):
            for j in range(MTO_START.get(gid, 1), MTO_START.get(gid, 1) + len(items)):
                out[f"{pre}-{j}"] = [1, "pieces"]
    return out


JS = JS.replace("__WA__", WHATSAPP).replace("__MAIL__", EMAIL).replace("__MINS__", json.dumps(wkl_mins(), separators=(",", ":")))


# Organization: only what the footer and header print (name, Sambhal, Uttar Pradesh, the mail and the WhatsApp number). Home, designs.html, bulk.html.
ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "Woodkari Exports", "alternateName": "Woodkari",
       "url": SITE + "/", "logo": SITE + "/icon-512.png", "email": EMAIL,
       "address": {"@type": "PostalAddress", "addressLocality": "Sambhal", "addressRegion": "Uttar Pradesh", "addressCountry": "IN"},
       "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": WA_PRINTED, "email": EMAIL},
       "sameAs": ["https://www.instagram.com/woodkariexports/"]}  # the Instagram link in the header
ORG_LD = json.dumps([
    {"@context": "https://schema.org", "@type": "WebSite", "name": "Woodkari", "alternateName": "Woodkari Exports", "url": SITE + "/"}, ORG])
ORG_ONLY_LD = json.dumps(ORG)

HELLO = "Hello Woodkari, I have a question."
BULK_MSG = "Hello Woodkari, I want a bulk order.\nPiece:\nQuantity:\nCity: "

# 25 pieces or more (D-582 c; wording settled in terms_sheet_24dec, audit F038). Orders under 25 keep ADV_RULE.
BULK_PAY = ("A 50% advance starts the order. The goods go with a proper bill. The other 50% is paid after the goods reach you. "
            "For bone inlay pieces and furniture, it is paid before dispatch.")
# Every answer repeats a line already checked on this site (ops/checks/2026-11-14-site-v2.md).
FAQ = [("What is the minimum for a bulk order?", "Most designs: 25 pieces of one design; some have a different minimum, shown on their design page or ask us."),
       ("Can you put our name or logo on the pieces?", "Yes, on the wooden pieces, by laser, on 50 pieces or more of one design: a hotel name, a company logo or a couple's names."),
       ("Can you change the size?", "Made to order; sizes on request."),
       ("How long does an order take?", "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you the time when you ask."),
       ("How does payment work?", "Fewer than 25 pieces. " + ADV_RULE + " For a piece above ₹10,000, such as furniture, a 50% advance. 25 pieces or more of one design. " + BULK_PAY + " Payment is by UPI or card."),
       ("Can I cancel or return a piece?", "You can cancel for free until we start making. Every piece is made for you, so there are no returns for a change of mind. If a piece arrives damaged, tell us on WhatsApp within 48 hours with an uncut unboxing video, and we replace it. The full terms are on the Order terms page."),
       ("Who pays for delivery?", "Ask us on WhatsApp. Where the price includes delivery, the product page says so."),
       ("What is the smallest order?", "25 pieces of one design; a first order of 10 pieces of one design works. Some items have their own minimum, shown on their page. Some boxes are sold online in packs, and the product page says so. For furniture, ask us on WhatsApp.")]


def pixel():
    """Meta Pixel base code + three events. No advanced matching, no personal data."""
    if not PIXEL_ID:
        return ""
    return ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
            f"fbq('init','{PIXEL_ID}');fbq('track','PageView');"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href')||'';"
            "if(h.indexOf('wa.me')>-1||h.indexOf('api.whatsapp.com')>-1)fbq('track','Contact');else if(h.indexOf('mailto:')===0)fbq('track','Lead')},true);"
            "document.addEventListener('DOMContentLoaded',function(){try{var s=document.querySelectorAll('script[type=\"application/ld+json\"]');for(var i=0;i<s.length;i++){var j=JSON.parse(s[i].textContent);if(j&&j['@type']==='Product'){var o=j.offers||{};"
            "fbq('track','ViewContent',{content_name:j.name,value:Number(o.lowPrice||o.price)||0,currency:'INR'});break}}}catch(x){}});</script>\n"
            f'<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={PIXEL_ID}&ev=PageView&noscript=1" alt=""></noscript>\n')


GADS_ID = "AW-18603302540"  # Google Ads account 301-310-2423 (30 Nov, GOOGLE-TRACK); empty = no Ads code
GADS_LABEL = "UeKKCKTWwMIdEIy936ZF"  # conversion action "WhatsApp click"
GADS_PREFILL = "Hello Woodkari, I found you on Google. I want to know about your wooden boxes and trays."  # Checker GO 30 Nov, ops/checks/2026-11-30-ad-wa-prefill.md


def google_ads():
    """Google Ads tag: a tap on our WhatsApp link counts as a conversion; ad visitors (gclid or utm_source=google) get the prefilled line. Live site only."""
    if PREVIEW or not GADS_ID:
        return ""
    js = ('gtag("config","%ID%");(function(){var re=/[?&](gclid=|utm_source=google(&|$))/,ad=re.test(location.search);'
          'try{if(ad)sessionStorage.setItem("wkad","1");ad=ad||sessionStorage.getItem("wkad")==="1"}catch(x){}'
          'var S=\'a[href*="wa.me/%WA%"]\';'
          'function pre(a){if(!ad)return;var p=a.getAttribute("href").split("?text="),t="";try{t=decodeURIComponent((p[1]||"").split("&")[0])}catch(x){}'
          'if(t.indexOf("I found you on Google")>-1)return;var h="Hello Woodkari, ";'
          't=t?h+"I found you on Google. "+(t.indexOf(h)===0?t.slice(h.length):t):"%LINE%";'
          'a.setAttribute("href",p[0].split("?")[0]+"?text="+encodeURIComponent(t))}'
          'document.addEventListener("DOMContentLoaded",function(){var l=document.querySelectorAll(S);for(var i=0;i<l.length;i++)pre(l[i])});'
          'document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(S);if(!a)return;pre(a);gtag("event","conversion",{send_to:"%ID%/%LABEL%"})},true)})()')
    js = js.replace("%ID%", GADS_ID).replace("%LABEL%", GADS_LABEL).replace("%LINE%", GADS_PREFILL).replace("%WA%", WHATSAPP)
    return "\n<script>" + js + "</script>"


def head(title, desc, path, image):
    robots = '<meta name="robots" content="noindex">' if PREVIEW else ""
    # Google Analytics 4 (property "Woodkari Exports", stream "Woodkari Exports website", ID from Friday 17 Nov); live site only
    ga = "" if PREVIEW else '<script async src="https://www.googletagmanager.com/gtag/js?id=G-BMRGF7V5ZR"></script>\n<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","G-BMRGF7V5ZR")</script>'
    ga = ga + google_ads()
    return f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,interactive-widget=resizes-content">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}
{ga}
{pixel()}<link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Woodkari">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{"img/" + image if image else "icon-512.png"}">
<meta name="theme-color" content="#1d4a3a">
<link rel="preload" href="{UP}fonts/instrument-serif-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{UP}fonts/hanken-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="{UP}favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="{UP}icon.svg">
<link rel="icon" type="image/png" sizes="96x96" href="{UP}icon-96.png">
<link rel="apple-touch-icon" href="{UP}apple-touch-icon.png">
<link rel="stylesheet" href="site.css?v={ASSET_V["css"]}">
<script>document.documentElement.className+=" js"</script>
<script src="site.js?v={ASSET_V["js"]}" defer></script>
</head>
"""


ASSET_V = {"css": "0", "js": "0", "sx": "0"}  # filled in main() from the file hashes


def search_data():
    items = []
    for p in PRODUCTS:
        sub = p["short"] + (" · " + bulk_line(p["slug"]) if p.get("bulk_only") else " · " + rupee(p["price"])) + " · " + ("Made to order" if p.get("mto") else "Plain photo of our piece")
        items.append({"n": p["name"], "s": sub, "u": p["slug"] + ".html", "i": f"{UP}img/{p['card'][0]}-600.webp"})
    for k, n in DESIGNS:
        items.append({"n": n, "s": "Made to order · in bulk", "u": wa("Hello Woodkari, I am asking about: " + n + "\nQuantity: "), "i": f"{UP}img/{k}.webp"})
    for it in OW:
        sub = ow_price_lines(it)[0] + (", GST included" if it["code"] in DIRECT_SALE else "")
        items.append({"n": it["name"], "s": f"Design {it['code']} · mango wood, made to order · {sub}", "u": mto_page(it["code"]), "i": f"{UP}img/{ow_key(it['code'])}-600.webp"})
    for it in NB:
        items.append({"n": it["name"], "s": f"Design {it['code']} · made to order, {bx_from(it)}", "u": mto_page(it["code"]), "i": f"{UP}img/{bx_key(it["code"])}-600.webp"})
    for it in LST:
        items.append({"n": it["name"], "s": f"Design {it['code']} · made to order, {it['price_text'].lower() if not it['price'] else it['price_text']}", "u": mto_page(it["code"]), "i": f"{UP}img/{it['pics'][0][1]}-600.webp" if it["pics"] else f"{UP}icon-96.png"})
    for gid, code, f, n in mto_items():
        items.append({"n": n, "s": f"Design {code} · made to order, " + (mto_pr(code)[0] if code in MTO_PRICE else "price on WhatsApp"), "u": mto_page(code), "i": f"{UP}img/m-{f}-600.webp"})
    items.append({"n": "Bulk and hotel orders", "s": "Trays and boxes from 25 of one design · Design picture", "u": "bulk.html", "i": f"{UP}img/room-front-600.webp"})
    return json.dumps(items).replace("</", "<\\/")


def header(cur):
    pv = '<div class="pv">Preview. Not the live site yet.</div>' if PREVIEW else ""
    tree = menu_tree()
    tabs = ""
    for g, gp, ss, tot in tree:
        c = ' aria-current="true"' if cur == gp else ""
        if len(ss) == 1:
            tabs += f'<div class="tg"><a href="{ss[0][1]}.html"{c}>{e(g)}</a></div>'
        else:
            tm = f'<a href="{gp}.html">All {e(g.lower())}</a>' + "".join(f'<a href="{p}.html">{e(n)}</a>' for n, p, c2 in ss)
            tabs += f'<div class="tg"><a href="{gp}.html"{c}>{e(g)}</a><div class="tm">{tm}</div></div>'
    tabs += f'<div class="tg"><a href="bulk.html"{" aria-current=true" if cur == "bulk" else ""}>Bulk orders</a></div>'
    top, panes = "", ""
    for i, (g, gp, ss, tot) in enumerate(tree):
        st = f'style="--d:{50 + i * 18}ms"'
        if len(ss) == 1:
            top += f'<a href="{ss[0][1]}.html" {st}>{e(g)}</a>'
        else:
            top += f'<a href="{gp}.html" data-pane="pn-{gp}" {st}>{e(g)}{TARR}</a>'
            panes += (f'<div class="pane sub" id="pn-{gp}" inert><button class="dm-back" type="button">{TBACK}{e(g)}</button>'
                      f'<a href="{gp}.html">All</a>' + "".join(f'<a href="{p}.html">{e(n)}</a>' for n, p, c2 in ss) + "</div>")
    top += f'<a href="bulk.html" style="--d:{50 + len(tree) * 18}ms">Bulk and hotel orders</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
{pv}<header class="hd">
<div class="wrap hd-top">
<div class="hd-l"><button class="ib menu" type="button" aria-label="Menu" aria-expanded="false" aria-controls="drawer">{MENU_ICON}</button><button class="ib search" type="button" aria-label="Search" aria-expanded="false" aria-controls="srch">{SEARCH_ICON}</button><span class="hd-note">Made in India since 2008</span></div>
<a class="logo" href="./" aria-label="Woodkari home"><b>Woodkari</b><small>EXPORTS</small></a>
<div class="hd-r"><a class="ib hd-ig" href="https://www.instagram.com/woodkariexports/" target="_blank" rel="noopener" aria-label="Instagram">{IG_ICON}</a><form class="hd-sb" role="search" onsubmit="return false">{SEARCH_ICON}<input type="search" placeholder="Search" aria-label="Search the pieces" autocomplete="off" enterkeyhint="search"></form><a class="hd-wa" href="{e(wa(HELLO))}">{WA_ICON}WhatsApp</a><a class="ib hd-waic" href="{e(wa(HELLO))}" aria-label="WhatsApp">{WA_OUT}</a></div>
</div>
<div class="tabs"><div><nav class="wrap" aria-label="Shop">{tabs}</nav></div></div>
</header>
<dialog class="drawer" id="drawer" aria-label="Menu"><div class="dr-in">
<div class="dm-hd"><div class="dm-l"><button class="ib" type="button" data-close aria-label="Close menu">{X_ICON}</button><a class="ib" href="{e(wa(HELLO))}" aria-label="WhatsApp">{WA_OUT}</a></div><a class="logo dm-logo" href="./" aria-label="Woodkari home"><b>Woodkari</b><small>EXPORTS</small></a><span></span></div>
<nav class="dm" aria-label="Menu"><div class="pane p0">{top}</div>{panes}</nav>
</div></dialog>
<dialog class="srch" id="srch" aria-label="Search" data-sx="search.json?v={ASSET_V["sx"]}"><div class="sr-in">
<div class="sr-bar"><input type="search" placeholder="Search trays, boxes, designs" aria-label="Search the pieces" autocomplete="off" enterkeyhint="search"><button class="ib" type="button" data-close aria-label="Close search">{X_ICON}</button></div>
<ul class="sr-list"></ul>
<p class="sr-none" hidden>Nothing by that name. <a href="{e(wa(HELLO))}">Ask us on WhatsApp</a>.</p>
</div></dialog>
"""


def foot_cats():
    return "".join(f'<a class="l" href="{gp}.html">{e(g)}</a>' for g, gp, ss, tot in menu_tree())


def trade_links():
    return "".join(f'<a class="l" href="{t["slug"]}.html">Wholesale {t["kind"]}</a>' for t in TRADE)


def footer():
    return f"""<footer class="ft"><div class="wrap">
<div><a class="fl" href="./" aria-label="Woodkari home"><img src="{UP}icon-96.png" width="40" height="40" alt=""><b>Woodkari</b></a>
<p>Woodkari Exports, Sambhal, Uttar Pradesh. Wooden and resin trays and boxes, making since 2008. Bulk orders from 25 pieces; a first order of 10 pieces of one design works.</p>
<p>GSTIN: 09ARPPU0389Q1ZI</p></div>
<div><h3>Shop</h3><div class="fcols">{foot_cats()}<a class="l" href="designs.html">Made to order designs</a><a class="l" href="bulk.html">Bulk and hotel orders</a>{trade_links()}<a class="l" href="terms.html">Order terms</a><a class="l" href="refund-cancellation.html">Refund and cancellation</a><a class="l" href="shipping.html">Shipping and delivery</a><a class="l" href="privacy.html">Privacy policy</a><a class="l" href="about.html">About us</a><a class="l" href="contact.html">Contact us</a><a class="l" href="./#engraving">Name and logo engraving</a><a class="l" href="./#questions">Questions</a></div></div>
<div><h3>Talk to us</h3><a class="l" href="{e(wa(HELLO))}">WhatsApp {WA_PRINTED}</a><a class="l" href="mailto:{EMAIL}">{EMAIL}</a></div>
<p class="fine">Design pictures show the look of a piece; wood grain and resin differ a little on every piece. Photos marked "from our workshop" are real photos.</p>
</div>
</footer>
<a class="fab" href="{e(wa(HELLO))}" aria-label="Chat on WhatsApp">{WA_ICON}</a>
"""


def price_html(p, cls="pr"):
    if p.get("bulk_only"):
        return f'<p class="{cls}">{bulk_line(p["slug"])}</p>'
    unit = f' <span>/ {e(p["unit"])}</span>' if p.get("unit") else ""
    return f'<p class="{cls}">{rupee(p["price"])}{unit}</p>'


def card(p):
    a, b = p["card"]
    alt, cap = next((x[1], x[2]) for x in p["imgs"] if x[0] == a)
    lab = cap.split(",")[0] if cap.startswith("Design") else cap
    hov = f'<img class="u" src="{UP}img/{b}-600.webp" alt="" width="600" height="600" loading="lazy">' if b else ""
    return f"""<a class="p" data-cat="{p['cat']}" href="{p['slug']}.html">
<div class="ph"><img src="{UP}img/{a}-600.webp" alt="{e(alt)}" width="600" height="600" loading="lazy">{hov}<span class="tag">{lab}</span></div>
<h3>{e(p['name'])}</h3><p class="sh">{e(p['short'])}</p>{price_html(p)}</a>"""


# Categories (owner D-332, 22 Nov): a side menu. A few top groups; each opens to "All" plus one page per product type.
# Every piece sits in exactly ONE product-type page (SUBS). A group or type with no live piece is left out of the menu and gets no page.
# (group name, group page, [(type name, page, intro)]); a group with one type is a single page and a direct link in the menu.
TAX = [
    ("Trays", "trays", [("Resin trays", "resin-trays"), ("Painted trays", "painted-trays"), ("Inlay trays", "inlay-trays"), ("Wooden trays", "wooden-trays")]),
    ("Tableware", "tableware", [("Bowls and platters", "bowls"), ("Boards", "boards"), ("Coasters", "coasters"), ("Napkin rings", "napkin-rings"),
                                ("Cake stands", "cake-stands"), ("Jars and jugs", "jars-and-jugs"), ("Kitchen and bar", "kitchen-and-bar")]),
    ("Home decor", "home-decor", [("Candle holders", "candle-holders"), ("Frames and mirrors", "frames-and-mirrors"), ("Clocks", "clocks"), ("Lamps", "lamps"),
                                  ("Decor and stands", "decor-and-stands")]),
    ("Boxes", "boxes", [("Jewellery boxes", "jewellery-boxes"), ("Tissue boxes", "tissue-boxes"), ("Gift and storage boxes", "gift-and-storage-boxes")]),
    ("Furniture", "furniture", [("Inlay chests", "inlay-chests"), ("Tables and stools", "tables-and-stools")]),
    ("Bathroom", "bathroom", [("Bathroom sets and vanity", "bathroom")]),
]
SUB_OF = {}  # page -> group page
for _g, _gp, _subs in TAX:
    for _n, _p in _subs:
        SUB_OF[_p] = _gp
LST_SUB = {"Coasters": "coasters", "Napkin rings": "napkin-rings", "Bowls": "bowls", "Boards": "boards", "Kitchen and bar": "kitchen-and-bar", "Bathroom": "bathroom",
           "Candle holders": "candle-holders", "Lamps": "lamps", "Clocks": "clocks", "Frames and mirrors": "frames-and-mirrors"}
LST_PAINTED = {"NP-06", "NP-08", "NP-09", "NP-10", "N100-024"}


def sub_of(key, name="", cat=""):
    """the one product-type page a piece belongs to"""
    fixed = {"navy-ivory-floral-tray": "resin-trays", "black-white-floral-tray-set": "resin-trays", "red-chevron-tray": "resin-trays", "gold-flake-resin-tray": "resin-trays",
             "fluted-box-tray": "wooden-trays", "room-tray": "wooden-trays",
             "d-coaster": "coasters", "d-tissue": "tissue-boxes", "d-roundbox": "gift-and-storage-boxes", "d-board": "boards", "d-cutlery": "kitchen-and-bar", "d-trivet": "kitchen-and-bar",
             "OW-01": "wooden-trays", "OW-18": "wooden-trays", "OW-32": "wooden-trays", "OW-33": "wooden-trays", "OW-37": "wooden-trays", "OW-03": "bowls", "OW-08": "boards",
             "OW-16": "coasters", "OW-25": "candle-holders", "OW-36": "gift-and-storage-boxes", "IC-N01": "jewellery-boxes",
             "PT-6": "bowls", "PT-8": "boards", "N100-096": "kitchen-and-bar", "N100-097": "bathroom", "NP-30": "jars-and-jugs", "N100-093": "jars-and-jugs", "N100-094": "jars-and-jugs", "SB-080": "inlay-trays", "UZ-026": "inlay-trays", "SB-103": "inlay-trays"}
    if key in fixed:
        return fixed[key]
    if key.startswith("PX-") or key.startswith("PT-"):
        return "painted-trays"
    if key.startswith("BS-"):
        return "bathroom"
    if key.startswith("RB-"):
        return "bowls"
    if key.startswith("WB-"):
        return "boards"
    if key.startswith("CS-"):
        return "candle-holders"
    if key.startswith("IC-"):
        return "inlay-chests"
    if key.startswith("OW-"):
        return "tables-and-stools"
    low = name.lower()
    if cat in LST_SUB:
        return LST_SUB[cat]
    if cat == "Trays":
        if key in LST_PAINTED:
            return "painted-trays"
        if "inlay" in low or "mother-of-pearl" in low:
            return "inlay-trays"
        if low.startswith("resin") or "resin" in low.split(" and ")[0] or "wood and resin" in low:
            return "resin-trays"
        return "wooden-trays"
    if cat == "Decor":
        return "cake-stands" if ("cake stand" in low or "tier" in low) else "decor-and-stands"
    if cat == "Boxes":
        return "tissue-boxes" if "tissue" in low else ("jewellery-boxes" if "jewellery" in low else "gift-and-storage-boxes")
    raise SystemExit("NO CATEGORY for " + key + " " + name)


# Home page: a small curated set (owner D-332: "Home screen pe sirf achhe achhe product"). The first 8 of HOME_PICKS that are live are shown;
# HOME_SPARE fills any gap (while the 22 Nov listings are not live yet, the spare ones carry the page).
HOME_PICKS = ["PX-02", "SB-001", "PX-05", "N100-001", "PX-09", "SB-007", "N100-017", "SB-066"]  # 22 Dec: no OW-33/36/37 (A569)
HOME_SPARE = ["OW-01", "OW-32", "N100-005"]


def all_cards():
    """every piece on the site: list of (key, name, sub page, card html), in a fixed order"""
    items = []
    for p in PRODUCTS:
        items.append((p["slug"], p["name"], "", card(p)))
    for k, n in DESIGNS:
        href = e(wa("Hello Woodkari, I am asking about: " + n + chr(10) + "Quantity: "))
        items.append((k, n, "", f'<a class="p" href="{href}"><div class="ph"><img src="{UP}img/{k}.webp" alt="{e(n)}, design picture" width="480" height="480" loading="lazy"><span class="tag">Made to order</span></div>'
                      f'<h3>{e(n)}</h3><p class="sh">Made to order · in bulk</p><p class="pr bo">Ask on WhatsApp</p></a>'))
    for it in OW:
        items.append((it["code"], it["name"], "", ow_card(it)))
    for it in NB:
        items.append((it["code"], it["name"], "", bx_card(it)))
    for gid, code, f, n in mto_items():
        items.append((code, n, "", f'<a class="p" href="{mto_page(code)}"><div class="ph"><img src="{UP}img/m-{f}-600.webp" alt="{e(MTO_ALT.get(code, n + ", design picture"))}" width="600" height="600" loading="lazy"><span class="tag">Made to order</span></div>'
                      f'<h3>{e(n)}</h3><p class="sh">Design {code} · made on order</p><p class="pr{"" if code in MTO_PRICE else " bo"}">{e(mto_pr(code)[0])}</p></a>'))
    for it in LST:
        items.append((it["code"], it["name"], it["cat"], lst_card(it)))
    lcat = {x["code"]: x["cat"] for x in LST}
    out = []
    for k, n, c, h in items:
        h = re.sub(r'data-cat="[^"]*" ', "", h, count=1)
        out.append((k, n, sub_of(k, n, lcat.get(k, "")), clean_card(h)))
    return out


ASK_ARR = ""


HONEST = "Pictures are design pictures. Your piece is made after you order."  # once above every grid


def clean_card(h):
    """card = picture, name, design number, price or the ask button (22 Dec). The picture badge and "made on order" go:
    the line above the grid says it once, and the product pages keep their picture labels."""
    h = re.sub(r'<span class="tag">[^<]*</span>', "", h, count=1)
    h = re.sub(r' · made (on|to) order(?=[<])', "", h, count=1)
    h = h.replace('<p class="sh">Made to order · in bulk</p>', '<p class="sh">In bulk</p>', 1)
    pr = re.search(r'<p class="pr( bo)?">([^<]*WhatsApp[^<]*)</p>', h)
    if pr:
        label = "Get price on WhatsApp" if pr.group(2) == "Price on WhatsApp" else pr.group(2)  # owner D-335
        long = re.fullmatch(r"Price on WhatsApp, from 25 (pieces|sets)", pr.group(2))
        if long:
            label = "Price on WhatsApp"  # the long line runs past the card on a phone
            h = re.sub(r'(<p class="sh">[^<]*)</p>', rf'\1 · from 25 {long.group(1)}</p>', h, count=1)  # the minimum stays on the card, in a normal line
        h = h.replace(pr.group(0), f'<p class="pr ask"><span>{label}</span></p>', 1)
    h = re.sub(r'(<p class="pr">Approx\. ₹[\d,]+</p>)', r'\1<p class="sh">GST and delivery extra</p>', h)
    return h.replace('<a class="p"', '<a class="p cc"', 1)


CARDS, CARD_BY = [], {}  # filled in main(), once every card builder exists


def menu_tree():
    """[(group name, group page, [(type name, page, count)], total)], only what has pieces"""
    cnt = {}
    for _, _, sp, _ in CARDS:
        cnt[sp] = cnt.get(sp, 0) + 1
    tree = []
    for g, gp, subs in TAX:
        ss = [(n, p, cnt[p]) for n, p in subs if cnt.get(p)]
        if ss:
            tree.append((g, gp, ss, sum(c for _, _, c in ss)))
    return tree


def home_picks():
    keys = [k for k in HOME_PICKS if k in CARD_BY]
    keys += [k for k in HOME_SPARE if k in CARD_BY and k not in keys][:max(0, 8 - len(keys))]
    keys = keys[:8]
    return keys, "\n".join(CARD_BY[k][2] for k in keys)


MAP_URL = "https://www.google.com/maps?q=Sambhal,+Uttar+Pradesh"
GST_SEARCH = "https://services.gst.gov.in/services/searchtp"
TRUST_LINE = "GST registered and MSME (Udyam) registered business, Sambhal, Uttar Pradesh."
TRUST_PICS = [("gst-trust-crop", 900, 445, "Top part of the GST registration certificate (Form GST REG-06) of Woodkari Exports (owner name covered)"),
              ("udyam-trust-crop", 900, 376, "Top part of the Udyam (MSME) registration certificate of Woodkari Exports")]


def registered_html():
    """'Registered business' block (SITE-TRUST v2, 5 Dec 18:09): home, contact, about; always right above the footer.
    Only the two cropped certificate pictures. Never the full certificates; the map shows Sambhal town only."""
    pics = "".join(f'<figure class="cert"><a href="{UP}img/{k}.png" target="_blank" rel="noopener" aria-label="Open the picture: {e(alt)}"><img src="{UP}img/{k}-900.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></a></figure>' for k, w, h, alt in TRUST_PICS)
    return f'''<section class="sec" id="registered"><div class="wrap">
<div class="hdr"><div><h2>Registered business</h2></div></div>
<div class="reg">{pics}</div>
<p class="regline">{e(TRUST_LINE)}</p>
<a class="lnk" href="{GST_SEARCH}" target="_blank" rel="noopener">Verify on the GST portal</a>
<div class="where">
<iframe src="{e(MAP_URL + "&output=embed")}" title="Map: Sambhal, Uttar Pradesh" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
<a class="lnk" href="{e(MAP_URL)}" target="_blank" rel="noopener">Open in Google Maps</a>
</div>
</div></section>'''


def faq_html():
    rows = "".join(f'<details name="faq"><summary>{e(q)}{PLUS}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    return f'<div class="faq">{rows}</div>'


# one plain picture for each of the six groups on the home page (all passed in photo_pass.csv)
GROUP_PIC = {"trays": "m-n100-005-a", "tableware": "m-wooden-meena-tray-2", "home-decor": "m-wooden-candle-stand-6", "boxes": "m-sb-022-a",
             "furniture": "m-bone-inlay-chest-1", "bathroom": "m-resin-bathroom-set-6"}


def shot(n, cls, cap, alt, w, h, sizes):
    return (f'<figure class="{cls}"><img src="{UP}img/workshop-{n}-800.webp" srcset="{UP}img/workshop-{n}-800.webp 800w, {UP}img/workshop-{n}.webp 1600w" sizes="{sizes}" '
            f'alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>')


def page_home():
    pick_keys, cards = home_picks()
    cats = "".join(
        f'<a class="ct" href="{ss[0][1] if len(ss) == 1 else gp}.html"><img src="{UP}img/{GROUP_PIC[gp]}-600.webp" alt="" width="600" height="600" loading="lazy"><b>{e(g)}</b><span>{tot} pieces</span></a>'
        for g, gp, ss, tot in menu_tree())
    bulk_rows = [("Minimum", "Most designs: 25 pieces of one design; some have a different minimum, shown on their design page or ask us"),
                 ("Name or logo", "By laser, from 50 pieces of one design"),
                 ("Making time", "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you"),
                 ("Payment", BULK_PAY),
                 ("Delivery", "At the buyer's cost, quoted before dispatch")]
    rows = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in bulk_rows)
    return head("Wooden & Resin Trays, Boxes in Bulk | Woodkari, India",
                "Mango wood and resin trays and boxes from India, making since 2008. Bulk from 25 pieces, a first order from 10, name or logo from 50.",
                "", "fluted-front.jpg") + f"""<body>
{header('all')}
<main id="main">
<section><div class="wrap hero">
<figure><img src="{UP}img/workshop-1-800.webp" srcset="{UP}img/workshop-1-800.webp 800w, {UP}img/workshop-1.webp 1600w" sizes="(min-width:900px) 55vw, 100vw" alt="Hands fitting a nine-compartment wooden box frame in our workshop" width="800" height="450" fetchpriority="high"><figcaption>Photo from our workshop</figcaption></figure>
<div>
<h1>Wooden trays, boxes and bowls, made to order.</h1>
<p>Bulk orders from 25 pieces of one design. Your name or logo from 50. A first order of 10 pieces of one design works.</p>
<div class="row"><a class="btn pri" href="designs.html">See the designs</a><a class="btn line" href="bulk.html">Bulk orders</a></div>
</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>What we make</h2><p>{HONEST}</p></div></div>
<nav class="cats" aria-label="Shop by kind">{cats}</nav>
</div></section>

<section class="sec" id="shop"><div class="wrap">
<div class="hdr"><div><h2>Some of our designs</h2><p>{HONEST} Ask us about delivery, unless the product page says it is included.</p></div></div>
<div class="grid four">
{cards}
</div>
</div></section>

<section class="sec" id="bulk"><div class="wrap split" style="align-items:start">
<div>
<h2>For hotels, shops and gifting.</h2>
<p class="lead">Hotels, gifting companies, shops and importers can order our trays and boxes from 25 pieces of a design. Made to order; sizes on request.</p>
<div class="row"><a class="btn pri" href="{e(wa(BULK_MSG))}">{WA_ICON}Discuss your order</a></div>
<p><a class="lnk" href="bulk.html">Bulk orders in detail</a></p>
</div>
<table class="terms-t"><tbody>{rows}</tbody></table>
</div></section>

<section class="sec" id="workshop"><div class="wrap">
<h2>The workshop</h2>
<div class="wst">
<p>Woodkari is a workshop in India, at work since 2008. Normally 15 to 20 people work on our orders. We cut the wood on a CNC router, engrave by laser and finish our wooden pieces by hand.</p>
<p>Our resin trays are made with other makers near our workshop.</p>
<p>Photos and a clip from our workshop.</p>
</div>
<div class="shots">
<figure class="vid"><video muted playsinline loop controls preload="none" poster="{UP}img/workshop-clip-poster.webp" width="1280" height="720" aria-label="Short silent clip of work in our workshop" data-ws-clip><source src="{UP}img/workshop-clip-3.mp4" type="video/mp4"></video><figcaption>Short clip from the workshop, without sound.</figcaption></figure>
{shot(2, "s2", "Hands on wooden planks held together by a black strap.", "Joining planks in our workshop", 800, 450, "(min-width:900px) 33vw, 92vw")}
{shot(3, "s3", "Wood held against a belt-driven wheel.", "Wood held at a belt-driven wheel in our workshop", 800, 535, "(min-width:900px) 33vw, 92vw")}
</div></section>

<section class="sec" id="engraving"><div class="wrap split rev">
<div class="fig eng"><img src="{UP}img/engraved-logo.webp" alt="Wooden serving board with the Woodkari Exports logo engraved by laser, design picture" width="1200" height="1200" loading="lazy"><span class="tag">Design picture</span></div>
<div>
<h2>Your name or logo, by laser.</h2>
<p class="lead">On 50 pieces or more of one design, we engrave a hotel name, a company logo or a couple's names.</p>
<div class="row"><a class="btn pri" href="{e(wa('Hello Woodkari, I want my name or logo engraved.' + chr(10) + 'Piece:' + chr(10) + 'Quantity: '))}">{WA_ICON}Ask about engraving</a></div>
</div>
</div></section>

<section class="sec" id="questions"><div class="wrap split" style="align-items:start">
<div><h2>Questions buyers ask</h2><p class="lead">Not here? Ask us on WhatsApp.</p></div>
{faq_html()}
</div></section>

<section class="end"><div class="wrap">
<h2>Tell us what you need.</h2>
<p>The piece, the size and how many. We reply on WhatsApp.</p>
<div class="row"><a class="btn pri" href="{e(wa(HELLO))}">{WA_ICON}Chat on WhatsApp</a><a class="btn line" href="mailto:{EMAIL}">{MAIL}{EMAIL}</a></div>
</div></section>
{registered_html()}
</main>
{footer()}
<script type="application/ld+json">{ORG_LD}</script>
</body></html>
"""


ASK_PRICE_PAGES = {"red-chevron-tray", "navy-ivory-floral-tray", "black-white-floral-tray-set", "gold-flake-resin-tray"}


def page_product(p):
    if p.get("bulk_only"):
        msg = f"Hello Woodkari, I want to order: {p['name']} ({bulk_line(p['slug']) if p['slug'] in BULK_ONLY_PRICE else 'from 25 sets' if p['slug'] in SET_KEYS else 'from 25 pieces'}).\nQuantity:\nMy city and PIN code: "
        btn = "Order on WhatsApp"
        if p["slug"] in ASK_PRICE_PAGES:  # no price on the page: ask for it, do not order (26 Dec check)
            msg = msg.replace("I want to order: ", "I want a price for: ")
            btn = "Ask the price on WhatsApp"
        stick_l = re.sub(r"Price on WhatsApp, from 25 \w+", "Price on WhatsApp", bulk_line(p["slug"]))  # short: the bar also holds the button
    else:
        msg = f"Hello Woodkari, I want to order: {p['name']} ({rupee(p['price'])}).\nMy city and PIN code: "
        btn = "Order on WhatsApp"
        stick_l = rupee(p["price"])
    figs = "".join(
        f'<figure><img src="{UP}img/{k}.webp" alt="{e(alt)}" width="1200" height="1200"{"" if i == 0 else " loading=lazy"}><figcaption>{e(cap)}</figcaption></figure>'
        for i, (k, alt, cap) in enumerate(p["imgs"]))
    facts = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in p["facts"])
    offer = {"@type": "Offer", "priceCurrency": "INR", "availability": "https://schema.org/MadeToOrder"}
    if p.get("price"):
        offer["price"] = p["price"]
    elif p["slug"] in BULK_ONLY_PRICE:
        offer["price"] = BULK_ONLY_PRICE[p["slug"]]
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": p["name"],
                     "image": f"{SITE}/img/{p['imgs'][0][0]}.webp", "description": p["lede"],
                     "brand": {"@type": "Brand", "name": "Woodkari"}, **({"offers": offer} if "price" in offer else {})})
    notes = ""
    if p.get("bulk_only"):
        notes += f'<p class="note">{moq_line(p["name"], p["slug"])}</p>\n<p class="note">Delivery extra.</p>'
    else:
        notes += '<p class="note">Ask us about delivery on WhatsApp.</p>'
    if p.get("mto"):
        notes += '<p class="note">Made to order. We tell you the making time on WhatsApp.</p>'
    more = "\n".join(clean_card(card(q)) for q in [x for x in PRODUCTS if x["slug"] != p["slug"]][:3])
    ogimg = {"fluted-box-tray": "fluted-front.jpg", "room-tray": "room-front.jpg"}.get(p["slug"], p["imgs"][0][0] + ".webp")
    bulk_l = "" if p.get("bulk_only") else '<a class="lnk more-l" href="bulk.html">Need 25 or more? Bulk orders' + ARROW + '</a>'
    pr = "" if p.get("bulk_only") else (f" {rupee(p['price'])} / {p['unit']}." if p.get('unit') else f" One piece {rupee(p['price'])}.")
    desc = fit(f"{p['desc']}{pr} {btn}.", f"{p['desc']}{pr}")
    return head(p["title"], desc, p["slug"] + ".html", ogimg) + f"""<body class="has-stick">
{header(p['cat'])}
<main id="main"><div class="wrap">
<p class="crumb"><a href="./#shop">All pieces</a> / {e(p['name'])}</p>
<div class="pd">
{gallery([k for k, _a, _c in p["imgs"]], figs)}
<div class="buy">
<h1>{e(p['name'])}</h1>
{price_html(p)}
{notes}
<div class="row"><a class="btn pri wide" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
<p class="lede">{e(p['lede'])}</p>
<p class="uses"><b>Good for:</b> {e(p['uses'])}</p>
<ul class="facts">{facts}</ul>
{bulk_l}
</div>
</div>
<section class="sec"><div class="hdr"><div><h2>More pieces</h2><p>{HONEST}</p></div></div><div class="grid more3">
{more}
</div></section>
</div></main>
<div class="stick"><b>{e(stick_l)}</b><a class="btn pri" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
{footer()}
<script type="application/ld+json">{ld}</script>
</body></html>
"""


def gallery(keys, figs):
    """One big picture, arrows, and a row of small pictures below (owner 16 Nov, like adouerwood.com)."""
    n = len(keys)
    if n < 2:
        return f'<div class="galw" style="--n:{n}"><div class="gal">{figs}</div></div>'
    th = "".join(f'<button type="button" class="th{" on" if i == 0 else ""}" data-i="{i}" aria-label="Picture {i + 1} of {n}"><img src="{UP}img/{k}-600.webp" alt="" width="600" height="600" loading="lazy"></button>' for i, k in enumerate(keys))
    return (f'<div class="galw has-th" style="--n:{n}"><div class="stage"><div class="gal">{figs}</div>'
            f'<button type="button" class="gnav gprev" aria-label="Previous picture" disabled>&#8249;</button>'
            f'<button type="button" class="gnav gnext" aria-label="Next picture">&#8250;</button></div>'
            f'<div class="thumbs">{th}</div></div>')


def page_design(gid, pre, title, line, items, i):
    f, n = items[i - MTO_START.get(gid, 1)]
    code = f"{pre}-{i}"
    msg = mto_msg(code, n)
    pics = mto_pics(f)
    figs = "".join(
        f'<figure><img src="{UP}img/{k}.webp" alt="{e(MTO_ALT.get(code, n + ", design picture"))}{"" if j == 0 else ", another view"}" width="1200" height="1200"{"" if j == 0 else " loading=lazy"}><figcaption>Design picture · made to order</figcaption></figure>'
        for j, k in enumerate(pics))
    if code in MTO_SIZES:
        fl = [("Design", code), ("Kind", title), ("Made", "On order")] + [(f"Size {sz}", rupee(pp)) for sz, pp in MTO_SIZES[code]]
    else:
        fl = [("Design", code), ("Kind", title), ("Made", "On order"), ("Price", mto_pr(code)[0] if code in MTO_PRICE else "On WhatsApp")] + ([(f"Size {sz}", "Price on WhatsApp") for sz in SIZES_ASK[code]] if code in SIZES_ASK else [("Size", DESIGN_SIZE[code])] if code in DESIGN_SIZE else [])
    facts = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in fl)
    pr_txt, pr_note = mto_pr(code)
    others = [(j, x) for j, x in enumerate(items, MTO_START.get(gid, 1)) if j != i and f"{pre}-{j}" not in MTO_HOLD][:3]
    more = "\n".join(clean_card(
        f'<a class="p" href="{mto_page(f"{pre}-{j}")}"><div class="ph"><img src="{UP}img/m-{ff}-600.webp" alt="{e(MTO_ALT.get(f"{pre}-{j}", nn + ", design picture"))}" width="600" height="600" loading="lazy"><span class="tag">Made to order</span></div>'
        f'<h3>{e(nn)}</h3><p class="sh">Design {pre}-{j} · made on order</p><p class="pr{"" if f"{pre}-{j}" in MTO_PRICE else " bo"}">{e(mto_pr(f"{pre}-{j}")[0])}</p></a>')
        for j, (ff, nn) in others)
    lede = MTO_TEXT.get(code) or f"Design {code}. {line}"
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": n, "sku": code,
                     "image": f"{SITE}/img/m-{f}.webp", "description": lede, "brand": {"@type": "Brand", "name": "Woodkari"},
                     "offers": dict({"@type": "Offer", "priceCurrency": "INR", "availability": "https://schema.org/MadeToOrder"}, **({"price": MTO_PRICE[code][0]} if code in MTO_PRICE else {}))})
    if code in MTO_SIZES:
        _d = json.loads(ld)
        _d["offers"] = [{"@type": "Offer", "priceCurrency": "INR", "price": pp, "name": sz, "availability": "https://schema.org/MadeToOrder"} for sz, pp in MTO_SIZES[code]]
        ld = json.dumps(_d)
    dline = MTO_TEXT.get(code) or line
    return head(fit_title(seo_name(gid, n), code), (fit(f"{n} (design {code}). {dline} Made to order. {pr_txt}. {pr_note}", f"{n}. Made to order. {pr_txt}. {pr_note}") if pr_note else fit(f"{n} (design {code}). {dline} Made to order; ask the price on WhatsApp.", f"{n}. {dline} Made to order; ask the price on WhatsApp.")), mto_page(code), f"m-{f}-600.webp") + f"""<body class="has-stick">
{header('mto')}
<main id="main"><div class="wrap">
<p class="crumb"><a href="designs.html">Made to order</a> / <a href="designs.html#g-{gid}">{e(title)}</a> / {code}</p>
<div class="pd">
{gallery(pics, figs)}
<div class="buy">
<h1>{e(n)}</h1>
<p class="pr{"" if pr_note else " bo"}">{e(pr_txt)}</p>
<p class="note">{"Made to order. " + e(pr_note) if pr_note else "Made to order. We reply with the price on WhatsApp." + (" Size confirmed on order." if code in SIZE_TO_CONFIRM else "")}</p>{"" if pr_note or gid in FURNITURE else chr(10) + '<p class="note">' + moq_line(n) + '</p>'}
<div class="row"><a class="btn pri wide" href="{e(wa(msg))}">{WA_ICON}{"Order on WhatsApp" if pr_note else "Ask the price on WhatsApp"}</a></div>
<p class="lede">{e(lede)}</p>
<ul class="facts">{facts}</ul>
<a class="lnk more-l" href="designs.html">All {ALL_N} designs{ARROW}</a>
</div>
</div>
<section class="sec"><div class="hdr"><div><h2>More {e(title.lower())}</h2><p>{HONEST}</p></div></div><div class="grid more3">
{more}
</div></section>
</div></main>
<div class="stick">{"<b>" + e(pr_txt) + "</b>" if pr_note else ""}<a class="btn pri" href="{e(wa(msg))}">{WA_ICON}{"Order on WhatsApp" if pr_note else "Ask the price on WhatsApp"}</a></div>
{footer()}
<script type="application/ld+json">{ld}</script>
</body></html>
"""


# Direct-sale checkout like a shop's "Buy now" (D-449): one Razorpay Payment Page per (design, pack, "advance" | "full"),
# each with ONE fixed amount. Fill the links in here only; the page never reads a link from the URL or from storage.
# Empty link = that button is hidden. A pack with no link at all falls back to the WhatsApp button as the main button,
# and a design with no link at all shows the page as before (pack list and one "Order now" WhatsApp button).
PAY_LINKS = {
    ("OW-37", 10, "advance"): "https://rzp.io/rzp/bYG54X9",  # ₹1,700
    ("OW-37", 10, "full"): "https://rzp.io/rzp/XVfrkW5h",     # ₹3,399
    ("OW-36", 2, "advance"): "https://rzp.io/rzp/lytLmIo",   # ₹1,400
    ("OW-36", 2, "full"): "https://rzp.io/rzp/zLOHrQ3",      # ₹2,799
    ("OW-36", 4, "advance"): "https://rzp.io/rzp/8DKqjBJ",   # ₹2,350
    ("OW-36", 4, "full"): "https://rzp.io/rzp/TK2cMCkq",      # ₹4,699
    ("OW-36", 10, "advance"): "https://rzp.io/rzp/X2nTfor",  # ₹5,600
    ("OW-36", 10, "full"): "https://rzp.io/rzp/CXZ05olt",     # ₹11,199
}
# (pieces, price, advance, name, per-box line). Prices: agency-research businesses/woodkari/direct_sale_price_decision.md v2;
# advances: D-448, Checker ops/checks/2026-11-25-advance-amounts.md (ARITHMETIC OK). The first pack is the default.
DS_PACKS = {
    "OW-37": [(10, 3399, 1700, "Pack of 10", "about ₹340 per box")],
    "OW-36": [(2, 2799, 1400, "Pack of 2", "about ₹1,400 per box"),
              (4, 4699, 2350, "Pack of 4", "about ₹1,175 per box"), (10, 11199, 5600, "Pack of 10", "about ₹1,120 per box")],
}


def ds_advance(price):
    """D-448: under ₹2,000 -> ₹200; ₹2,000 or more -> 50%, rounded up to a whole rupee"""
    return 200 if price < 2000 else -(-price // 2)


def ds_link(code, n, kind):
    return PAY_LINKS.get((code, n, kind), "").strip()


# machine locks: every advance follows the rule; every link is empty or a plain https link; no stray keys
for _c, _ps in DS_PACKS.items():
    for _n, _p, _a, _nm, _pb in _ps:
        assert _a == ds_advance(_p), f"advance for {_c} {_nm} is {_a}, the rule gives {ds_advance(_p)}"
for _k, _v in PAY_LINKS.items():
    assert _k[0] in DS_PACKS and _k[1] in [x[0] for x in DS_PACKS[_k[0]]] and _k[2] in ("advance", "full"), f"unknown pay link key {_k}"
    assert _v == "" or re.fullmatch(r"https://[^\s\"'<>]+", _v.strip()), f"pay link {_k} must be empty or an https link"

# Only on a page with at least one pay link: pack chips, pay buttons, sticky bar with the pay buttons.
DS_CSS = ("<style>.ob [hidden],.stick [hidden]{display:none!important}"
          ".ob[data-ds] .pr{line-height:1.3}.ob[data-ds] .pr span{display:inline-block}"
          ".pk-ch{border:0;margin:16px 0 4px;padding:0;min-width:0;display:none}.js .pk-ch{display:block}"
          ".pk-ch legend{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}"
          ".pk-g{display:grid;grid-template-columns:1fr 1fr;gap:8px}"
          ".chip{position:relative;display:flex;flex-direction:column;gap:2px;padding:10px 12px;border:1px solid var(--line);border-radius:var(--r);background:#fff;cursor:pointer;-webkit-tap-highlight-color:transparent}"
          ".chip input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}"
          ".chip .cn{font-size:15px;font-weight:600;color:var(--ink)}.chip .cp{font-size:16px;font-weight:600;color:var(--green);font-variant-numeric:tabular-nums lining-nums}.chip .cb{font-size:13px;color:var(--soft)}"
          ".chip.on,.chip:has(input:checked){border-color:var(--green);box-shadow:inset 0 0 0 1px var(--green);background:var(--mist)}"
          ".chip:has(input:focus-visible){outline:2px solid var(--green);outline-offset:2px}"
          ".payb{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:20px}.payb .btn{min-height:52px;padding:12px 10px;white-space:nowrap}"
          ".ob .payb.sel{display:none}.js .ob .payb.sel{display:grid}"
          ".pk-rows{list-style:none;margin:14px 0 0;padding:0}.js .pk-rows{display:none}"
          ".pk-rows li{padding:12px 0;border-top:1px solid var(--line)}.pk-rows li:last-child{border-bottom:1px solid var(--line)}"
          ".pk-rows .pkr{margin:0;font-size:16px}.pk-rows .pkr span{color:var(--soft);font-size:14px}.pk-rows .payb{margin-top:10px}"
          ".buy .ob .wa-l{margin-top:12px}.wa-l a{color:var(--green);font-weight:600;text-decoration:underline;text-underline-offset:3px}"
          "@media(max-width:520px){.payb{grid-template-columns:1fr}}"
          ".stick.ds{flex-wrap:wrap;gap:8px 10px}.stick.ds b{flex:0 0 100%;font-size:16px}"
          ".stick.ds .btn{flex:1 1 0;min-width:0;padding:10px 8px;font-size:15px;white-space:nowrap;gap:8px}"
          ".stick.ds .wa-ask{flex-grow:1.2}"
          "@media(max-width:380px){.stick.ds .btn{font-size:14px;padding:10px 4px}.stick.ds .wa-ask{flex-grow:1.45}}"
          "@media(max-width:350px){.stick.ds .btn{font-size:14px;padding:10px 5px}}"
          "@media(max-width:959px){body.has-stick{padding-bottom:calc(112px + env(safe-area-inset-bottom))}}</style>\n")
# Only on a page with at least one pay link.
# (1) Meta pixel: a tap on "Pay advance" / "Pay full" sends InitiateCheckout once per page view, with the amount; then the link opens.
#     No fbq (blocked or not loaded) or an error: nothing happens here and the link works as a plain link. Existing events untouched.
# (2) Pack chips: the chosen pack sets the price line, the sticky label and both pay buttons from the radio's data attributes,
#     which the build writes from PAY_LINKS (nothing from the URL or storage). A pack with no link shows the WhatsApp button instead.
DS_JS = ("<script>(function(){var done=0;document.addEventListener('click',function(e){"
         "var a=e.target.closest&&e.target.closest('a[data-pay]');if(!a||done||!a.getAttribute('href'))return;done=1;"
         "try{if(typeof window.fbq!=='function')return;"
         "window.fbq('track','InitiateCheckout',{content_ids:[a.getAttribute('data-pay')],content_type:'product',value:Number(a.getAttribute('data-value'))||0,currency:'INR'});"
         "if(e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||a.target)return;"
         "e.preventDefault();var h=a.href;setTimeout(function(){location.href=h},300)}catch(x){}},true)})();\n"
         "(function(){var d=document,ob=d.querySelector('.ob[data-ds]');if(!ob||!ob.querySelector('input[name=pk]'))return;"
         "function setBox(box,s,pk){if(!box)return 0;var any=0;"
         "[['adv','Pay advance '],['full','Pay full ']].forEach(function(k){var a=box.querySelector('.pay-'+k[0]);if(!a)return;var h=s[k[0]+'Href']||'';"
         "if(/^https:\\/\\//.test(h)){a.setAttribute('href',h);a.hidden=false;any=1}else{a.removeAttribute('href');a.hidden=true}"
         "a.textContent=k[1]+s[k[0]+'Txt'];a.setAttribute('data-value',s[k[0]+'Amt']);a.setAttribute('data-pack',pk)});"
         "var w=box.querySelector('.wa-main');if(w)w.hidden=!!any;return any}"
         "function apply(){var r=ob.querySelector('input[name=pk]:checked');if(!r)return;var s=r.dataset;"
         "var pr=ob.querySelector('.pr');if(pr&&pr.firstChild)pr.firstChild.nodeValue=s.price+' ';var u=pr&&pr.querySelector('span');if(u)u.textContent=s.unit;"
         "var sl=d.querySelector('.stick .sl');if(sl)sl.textContent=s.stick;"
         "var any=setBox(ob.querySelector('.payb.sel'),s,r.value);setBox(d.querySelector('.stick'),s,r.value);"
         "var wl=ob.querySelector('.wa-l');if(wl)wl.hidden=!any;"
         "[].forEach.call(ob.querySelectorAll('.chip'),function(c){c.classList.toggle('on',!!c.querySelector('input:checked'))})}"
         "ob.addEventListener('change',function(e){if(e.target&&e.target.name==='pk')apply()});"
         "addEventListener('pageshow',apply);apply()})();</script>\n")

# Direct-sale pages: text that is not a price (prices and advances are in DS_PACKS).
DIRECT_SALE = {
    "OW-36": dict(msg="Hello Woodkari, I want to order the 9-compartment mango wood gift box.",
                  adv="Advance: 50% of the pack price starts the making. Or pay the full amount now. The balance is paid before dispatch.",
                  bulk="25 pieces or more: ₹530 per piece. Bulk: delivery extra, 50% advance.", meta="Pack of 2 ₹2,799, GST and delivery in India included.",
                  first="Made to order. GST included, delivery in India included. ₹1,400 advance, the balance before dispatch.",
                  ask="Hello Woodkari, I have a question about the 9-compartment box"),
    "OW-37": dict(msg="Hello Woodkari, I want to order a pack of 10 of the 4-compartment mango wood box.",
                  adv="Advance ₹1,700 starts the making. The balance ₹1,699 is paid before dispatch. Or pay the full amount now.",
                  bulk="25 pieces or more: ask on WhatsApp.", meta="Pack of 10 ₹3,399, delivery in India included.",
                  wa_covers_bulk=True,
                  first="Made to order. GST included, delivery in India included. ₹1,700 advance, the balance before dispatch.",
                  ask="Hello Woodkari, I have a question about the 4-compartment box, pack of 10"),  # with pay buttons, "Questions or 25+ pieces? Order on WhatsApp" replaces the bulk line
}
# lock: the OW-37 concrete line says the same numbers as DS_PACKS
assert DIRECT_SALE["OW-37"]["adv"] == f"Advance {rupee(DS_PACKS['OW-37'][0][2])} starts the making. The balance {rupee(DS_PACKS['OW-37'][0][1] - DS_PACKS['OW-37'][0][2])} is paid before dispatch. Or pay the full amount now."



for _c, _d in DIRECT_SALE.items():
    assert rupee(DS_PACKS[_c][0][2]) + " advance" in _d["first"], f"first-screen line of {_c} must state the advance of the first pack"

# "Who you buy from" block under the order block of the direct-sale pages (D-450: trust fixes that need nothing from the owner).
# Only lines that are already public on the site; sources in agency-research businesses/woodkari/site/direct_sale_25nov/CHANGES.md (v12).
# The Razorpay line shows only when the page has at least one pay link. No photo: build/photo_pass.csv has no real workshop or maker photo.
TB_CSS = ("<style>.mto-line{margin:0 0 14px;font-size:15px;line-height:1.45;color:var(--ink)}.whofrom{margin-top:26px;padding-top:18px;border-top:1px solid var(--line)}"
          ".whofrom h2{margin:0 0 8px;font:600 15px/1.3 var(--sans);letter-spacing:.01em;color:var(--ink)}"
          ".whofrom ul{list-style:none;margin:0;padding:0}.whofrom li{margin:0 0 6px;font-size:15px;line-height:1.5;color:var(--soft)}"
          ".whofrom a{color:var(--green);text-decoration:underline;text-underline-offset:3px}</style>\n")


def trust_block(live):
    lines = ['Woodkari Exports is a maker of wooden and resin trays and boxes in India.',
             'Woodkari Exports, Sambhal, Uttar Pradesh, India.',
             f'WhatsApp <a href="{e(wa(HELLO))}">{WA_PRINTED}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a>',
             'Made to order: we message you on WhatsApp after you pay.']
    if live:
        lines.append('Pay securely with Razorpay: UPI, cards, netbanking, wallets.')
    return ('<section class="whofrom" aria-labelledby="whofrom-h"><h2 id="whofrom-h">Who you buy from</h2><ul>'
            + "".join(f"<li>{x}</li>" for x in lines) + "</ul></section>")


def ds_btns(code, n, adv, price, sel=False, stick=False):
    """the two pay buttons of one pack (a hidden button where the link is empty); sel=True: the block that the chips drive"""
    la, lf = ds_link(code, n, "advance"), ds_link(code, n, "full")
    if stick:  # sticky bar: "Pay advance" stays, "Pay full" is replaced by a WhatsApp question (full payment stays in the buy box)
        return (f'<a class="btn pri pay-adv"{(" href=" + chr(34) + e(la) + chr(34)) if la else " hidden"} data-pay="{code}" data-pack="{n}" data-value="{adv}">Pay advance {rupee(adv)}</a>'
                f'<a class="btn line wa-ask" href="{e(wa(DIRECT_SALE[code]["ask"]))}">WhatsApp par poochein</a>')
    out = (f'<a class="btn pri pay-adv"{(" href=" + chr(34) + e(la) + chr(34)) if la else " hidden"} data-pay="{code}" data-pack="{n}" data-value="{adv}">Pay advance {rupee(adv)}</a>'
           f'<a class="btn line pay-full"{(" href=" + chr(34) + e(lf) + chr(34)) if lf else " hidden"} data-pay="{code}" data-pack="{n}" data-value="{price}">Pay full {rupee(price)}</a>')
    return out

def ow_card(it, anchor=False):
    """a card for designs.html (anchor=True gives it the id that the chips and :target use) and for "More" rows"""
    top, _ = ow_price_lines(it)
    pr = f'<p class="pr">{top}</p>'
    aid = f' id="{it["code"]}"' if anchor else ""
    return (f'<a class="p"{aid} href="{mto_page(it["code"])}"><div class="ph"><img src="{UP}img/{ow_key(it["code"])}-600.webp" alt="{e(it["name"])}, design picture" width="600" height="600" loading="lazy"><span class="tag">Made to order</span></div>'
            f'<h3>{e(it["name"])}</h3><p class="sh">Design {it["code"]} · mango wood{" · GST included" if it["code"] in DIRECT_SALE else ""}</p>{pr}</a>')


def page_ow(it):
    """One acacia made-to-order item: same layout as page_design, with the price lines from the catalogue and no size."""
    code, n = it["code"], it["name"]
    top, second = ow_price_lines(it)
    if it["price"]:
        msg = f"Hello Woodkari, I want to order design {code}: {n} ({top}).\nQuantity:\nMy city and PIN code: "
        btn = stick_btn = "Order on WhatsApp"
        stick_l = top
        price = f'<p class="pr">{top}</p>\n<p class="note">{e(second)}</p>\n<p class="note">Ask us about delivery on WhatsApp.</p>'
        meta_price = (f"{top}; {second[0].lower() + second[1:].rstrip('.')}." if it.get("unit") == "set" else f"One piece {top}; {second[0].lower() + second[1:].rstrip('.')}.")
    else:
        unpriced = code not in BULK_ONLY_PRICE
        msg = f"Hello Woodkari, I want to order design {code}: {n} ({'from 25 pieces' if unpriced else top}).\nQuantity:\nMy city and PIN code: "
        btn = stick_btn = "Order on WhatsApp"
        if unpriced:  # no price on the page: ask for it, do not order (26 Dec check)
            msg = msg.replace("I want to order design", "I want a price for design")
            btn = stick_btn = "Ask the price on WhatsApp"
        stick_l = "Price on WhatsApp" if unpriced else f"{rupee(BULK_ONLY_PRICE[code])} each, 25 or more"  # short: the bar also holds the button
        price = f'<p class="pr">{e(top)}</p>\n<p class="note">{moq_line(n, code)}</p>\n<p class="note">Delivery extra.</p>'
        meta_price = top + "."
    order_block = stick_ds = first_line = ""
    live = False
    if code in DIRECT_SALE:
        # direct sale: prices and advances from DS_PACKS, links from PAY_LINKS (D-448, D-449)
        ds = DIRECT_SALE[code]
        packs = DS_PACKS[code]
        msg = ds["msg"]
        btn = stick_btn = "Order now"
        n0, p0, a0, nm0, pb0 = packs[0]
        unit0 = nm0 + (" · " + pb0 if pb0 else "") + " · GST included"
        stick_l = f"{rupee(p0)} · GST included"
        price = ""
        wa_u = e(wa(msg))
        live = any(ds_link(code, x[0], k) for x in packs for k in ("advance", "full"))
        notes = (f'<p class="note">Price is GST included, with delivery in India.</p>\n<p class="note">{e(ds["adv"])}</p>\n'
                 '<p class="note">Made to order. After you pay, we message you on WhatsApp to confirm your order and the making time. You can cancel for free until we start making.</p>\n'
                 '<p class="note">The box comes empty. Wood colour and grain vary from piece to piece.</p>\n')
        if not live:
            # no link yet: the page as before (pack list and one "Order now" WhatsApp button)
            lst = ('<ul class="obp">' + "".join(f"<li><b>{e(nm)}</b><span>{e(rupee(pr) + ' · ' + pb + ' · GST included')}</span></li>" for _, pr, _, nm, pb in packs[1:]) + "</ul>\n") if len(packs) > 1 else ""
            order_block = f"""<div class="ob">
<p class="pr">{e(rupee(p0))} <span>{e(unit0)}</span></p>
{lst}{notes}<div class="row"><a class="btn pri wide" href="{wa_u}">{WA_ICON}Order now</a></div>
<p class="note">{e(ds["bulk"])}</p>
</div>"""
        else:
            multi = len(packs) > 1
            any0 = bool(ds_link(code, n0, "advance") or ds_link(code, n0, "full"))
            wa_main = f'<a class="btn pri wide wa-main" href="{wa_u}"{"" if not any0 else " hidden"}>{WA_ICON}Order now</a>'
            chips = rows = ""
            if multi:
                def chip(x, first):
                    n, pr, ad, nm, pb = x
                    la, lf = ds_link(code, n, "advance"), ds_link(code, n, "full")
                    data = (f' data-price="{e(rupee(pr))}" data-unit="{e(nm + (" · " + pb if pb else "") + " · GST included")}" data-stick="{e(rupee(pr) + " · GST included")}"'
                            f' data-adv-href="{e(la)}" data-adv-amt="{ad}" data-adv-txt="{e(rupee(ad))}" data-full-href="{e(lf)}" data-full-amt="{pr}" data-full-txt="{e(rupee(pr))}"')
                    return (f'<label class="chip{" on" if first else ""}"><input type="radio" name="pk" value="{n}" autocomplete="off"{" checked" if first else ""}{data}>'
                            f'<span class="cn">{e(nm)}</span><span class="cp">{e(rupee(pr))}</span><span class="cb">GST included</span>{("<span class=" + chr(34) + "cb" + chr(34) + ">" + e(pb) + "</span>") if pb else ""}</label>')
                chips = ('<fieldset class="pk-ch"><legend>Choose a pack</legend><div class="pk-g">' + "".join(chip(x, i == 0) for i, x in enumerate(packs)) + "</div></fieldset>\n")
                def row(x):
                    n, pr, ad, nm, pb = x
                    has = ds_link(code, n, "advance") or ds_link(code, n, "full")
                    b2 = ds_btns(code, n, ad, pr) if has else f'<a class="btn line" href="{wa_u}">{WA_ICON}Order on WhatsApp</a>'
                    return f'<li><p class="pkr"><b>{e(nm)} {e(rupee(pr))}</b> <span>GST included{(" · " + e(pb)) if pb else ""}</span></p><div class="payb">{b2}</div></li>'
                rows = '<ul class="pk-rows">' + "".join(row(x) for x in packs) + "</ul>\n"
            order_block = f"""<div class="ob" data-ds="{code}">
<p class="pr" aria-live="polite">{e(rupee(p0))} <span>{e(unit0)}</span></p>
{chips}{rows}{notes}<div class="payb{" sel" if multi else ""}">{ds_btns(code, n0, a0, p0)}</div>
<div class="row">{wa_main}</div>
<p class="note wa-l"{"" if any0 else " hidden"}>Questions or 25+ pieces? <a href="{wa_u}">Order on WhatsApp</a></p>
{"" if ds.get("wa_covers_bulk") else '<p class="note">' + e(ds["bulk"]) + '</p>' + chr(10)}</div>"""
            stick_ds = (f'<div class="stick ds"><b class="sl">{e(stick_l)}</b>{ds_btns(code, n0, a0, p0, stick=True)}'
                        f'<a class="btn pri wa-main" href="{wa_u}"{"" if not any0 else " hidden"}>{WA_ICON}Order now</a></div>')
        meta_price = ds["meta"]
        first_line = f'<p class="mto-line">{e(ds["first"])}</p>\n'
        order_block += "\n" + trust_block(live)
    ask = top == "Price on WhatsApp"
    if ask:
        btn = stick_btn = "Ask the price on WhatsApp"
    meta_wood = "Mango wood, other woods on request." if ow_wood(it) == "acacia" else OW_MATERIAL_MANGO
    shown = [(x, v) for x, v in zip("abcdef", it["views"]) if x not in it.get("skip", "")]
    keys = [ow_key(code, x) for x, _ in shown]
    figs = "".join(
        f'<figure><img src="{UP}img/{k}.webp" alt="{e(n)}, {e(v)}, design picture" width="1200" height="1200"{"" if j == 0 else " loading=lazy"}><figcaption>Design picture · made to order</figcaption></figure>'
        for j, (k, (_, v)) in enumerate(zip(keys, shown)))
    facts = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in
                    [("Design", code), ("Material", OW_MATERIAL if ow_wood(it) == "acacia" else OW_MATERIAL_MANGO), ("Size", it.get("size", OW_SIZE)), ("Made", "On order")])
    more = "\n".join(clean_card(ow_card(x)) for x in ([x for x in OW if x["code"] != code and ow_wood(x) == ow_wood(it)] + [x for x in OW if ow_wood(x) != ow_wood(it)])[:3])
    lede = f"Design {code}. {it['what']}"
    offer = {"@type": "Offer", "priceCurrency": "INR", "availability": "https://schema.org/MadeToOrder"}
    if it["price"]:
        offer["price"] = it["price"]
    elif code in BULK_ONLY_PRICE:
        offer["price"] = BULK_ONLY_PRICE[code]
        offer["eligibleQuantity"] = {"@type": "QuantitativeValue", "minValue": 25, "unitText": "pieces"}
    if it.get("pack"):  # the price is for the whole pack: say so in the offer and in the schema name, so it is never read as a single-piece price
        offer["name"] = f"Pack of {it['pack']}"
        offer["description"] = f"Price is for a pack of {it['pack']} pieces, GST and delivery in India included."
        offer["eligibleQuantity"] = {"@type": "QuantitativeValue", "value": it["pack"], "unitText": "pieces"}
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": n + (f", pack of {it['pack']}" if it.get("pack") else ""), "sku": code,
                     "image": f"{SITE}/img/{keys[0]}.webp", "description": f"{lede} {OW_MATERIAL if ow_wood(it) == "acacia" else OW_MATERIAL_MANGO}", "material": "Mango wood",
                     "brand": {"@type": "Brand", "name": "Woodkari"}, "offers": offer})
    ld_obj = json.loads(ld)
    if "price" not in offer:  # an offer without a price is not valid structured data
        del ld_obj["offers"]
        ld = json.dumps(ld_obj)
    stick = stick_ds if live else f'<div class="stick">{"" if ask else "<b>" + e(stick_l) + "</b>"}<a class="btn pri" href="{e(wa(msg))}">{WA_ICON}{stick_btn}</a></div>'
    out = head(fit_title(seo_name(OW_GID if ow_wood(it) == "acacia" else "mango", n), code), fit(f"{it['what']} Design {code}. {meta_wood} Made to order. {meta_price}", f"{it['what']} {meta_wood} Made to order. {meta_price}"),
                mto_page(code), f"{keys[0]}-600.webp") + f"""<body class="has-stick">
{header('mto')}
<main id="main"><div class="wrap">
<p class="crumb"><a href="designs.html">Made to order</a> / <a href="designs.html#g-{OW_GID if ow_wood(it) == 'acacia' else 'mango'}">{e(OW_CHIP if ow_wood(it) == 'acacia' else MG_CHIP)}</a> / {code}</p>
{first_line}<div class="pd">
{gallery(keys, figs)}
<div class="buy">
<h1>{e(n)}</h1>
{order_block if order_block else price + chr(10) + '<p class="note">Made to order. We tell you the making time on WhatsApp.' + (" Size confirmed on order." if code in SIZE_ON_ORDER else "") + '</p>' + chr(10) + '<div class="row"><a class="btn pri wide" href="' + e(wa(msg)) + '">' + WA_ICON + btn + '</a></div>'}
<p class="lede">{e(lede)}</p>
<ul class="facts">{facts}</ul>
<a class="lnk more-l" href="designs.html">All {ALL_N} designs{ARROW}</a>
</div>
</div>
<section class="sec"><div class="hdr"><div><h2>{"More in mango wood" if ow_wood(it) == "acacia" else "More made to order"}</h2><p>{HONEST}</p></div></div><div class="grid more3">
{more}
</div></section>
</div></main>
{stick}
{footer()}
<script type="application/ld+json">{ld}</script>
{DS_JS if live else ""}</body></html>
"""
    if code in DIRECT_SALE:
        out = out.replace("</head>", TB_CSS + (DS_CSS if live else "") + "</head>", 1)
    return out


def lst_card(it, anchor=False):
    aid = f' id="{it["code"]}"' if anchor else ""
    pr = e(it["price_text"])
    pic = f'<img src="{UP}img/{it["pics"][0][1]}-600.webp" alt="{e(it["name"])}, design picture" width="600" height="600" loading="lazy">' if it["pics"] else NOPIC
    return (f'<a class="p"{aid} href="{mto_page(it["code"])}"><div class="ph">{pic}<span class="tag">Made to order</span></div>'
            f'<h3>{e(it["name"])}</h3><p class="sh">Design {it["code"]} · made on order</p><p class="pr">{pr}</p></a>')


def page_lst(it):
    """One listing from the 22 Nov CSV: same layout as page_ow."""
    code, n = it["code"], it["name"]
    top = it["price_text"]
    if it["price"]:
        msg = f"Hello Woodkari, I want to order design {code}: {n} ({top}).\nQuantity:\nMy city and PIN code: "
        price = f'<p class="pr">{e(top)}</p>\n<p class="note">Minimum order: {e(it["moq"])}.</p>\n<p class="note">Delivery is extra. We tell you the amount on WhatsApp.</p>'
        meta_price = f"{top}; minimum order {it['moq']}."
    else:
        msg = f"Hello Woodkari, I want a price for design {code}: {n}.\nQuantity:\nMy city and PIN code: "
        price = f'<p class="pr">{e(top)}</p>\n<p class="note">Delivery extra.</p>'
        meta_price = top + "."
    keys = [k for _, k, _ in it["pics"]]
    ask = top == "Price on WhatsApp"
    btn = "Ask the price on WhatsApp" if ask else "Order on WhatsApp"
    figs = "".join(
        f'<figure><img src="{UP}img/{k}.webp" alt="{e(n)}{LST_VIEWS.get(x, "")}, design picture" width="1200" height="1200"{"" if j == 0 else " loading=lazy"}><figcaption>Design picture · made to order</figcaption></figure>'
        for j, (x, k, _) in enumerate(it["pics"])) or f"<figure>{NOPIC}</figure>"
    facts = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in
                    [("Design", code), ("Material", it["material"]), ("Size", it["size"]), ("Minimum order", it["moq"]), ("Made", "On order")])
    more = "\n".join(clean_card(lst_card(x)) for x in sorted([y for y in LST if y["cat"] == it["cat"] and y["code"] != code], key=lambda y: not y["pics"])[:3])
    gid = lst_gid(it["cat"])
    offer = {"@type": "Offer", "priceCurrency": "INR", "availability": "https://schema.org/MadeToOrder"}
    if it["price"]:
        offer["price"] = it["price"]
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": n, "sku": code,
                     **({"image": f"{SITE}/img/{keys[0]}.webp"} if keys else {}), "description": f"{it['what']} Material: {it['material']}.", **({} if it["material"].startswith("Not fixed yet") else {"material": it["material"]}),
                     "brand": {"@type": "Brand", "name": "Woodkari"}, "offers": offer})
    meta_mat = "Material to be confirmed with your quote" if it["material"].startswith("Not fixed yet") else it["material"]
    return head(fit_title(n, code), fit(f"{n}. Design {code}. {meta_mat}. Made to order. {meta_price}", f"{n}. Design {code}. Made to order. {meta_price}", f"{n}. Made to order. {meta_price}", f"{n}. Made to order."),
                mto_page(code), f"{keys[0]}-600.webp" if keys else "") + f"""<body class="has-stick">
{header('mto')}
<main id="main"><div class="wrap">
<p class="crumb"><a href="designs.html">Made to order</a> / <a href="designs.html#g-{gid}">{e(it["cat"])}</a> / {code}</p>
<div class="pd">
{gallery(keys or [""], figs)}
<div class="buy">
<h1>{e(n)}</h1>
{price}
<p class="note">Made to order. We tell you the making time on WhatsApp.</p>
<div class="row"><a class="btn pri wide" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
<p class="lede">{e(it["what"])}</p>
<ul class="facts">{facts}</ul>
<a class="lnk more-l" href="designs.html">All {ALL_N} designs{ARROW}</a>
</div>
</div>
{('<section class="sec"><div class="hdr"><div><h2>More made to order</h2><p>' + HONEST + '</p></div></div><div class="grid more3">' + more + '</div></section>') if more else ''}
</div></main>
<div class="stick">{"" if ask else "<b>" + e(top) + "</b>"}<a class="btn pri" href="{e(wa(msg))}">{WA_ICON}{btn}</a></div>
{footer()}
<script type="application/ld+json">{ld}</script>
</body></html>
"""


# nouns for the "Show all N ..." buttons
GROUP_NOUN = {"trays": "trays", "tableware": "tableware pieces", "home-decor": "home decor pieces", "boxes": "boxes", "furniture": "furniture pieces", "bathroom": "bathroom pieces"}
DESIGNS_PRICE_LINE = ("Bulk orders from 25 pieces of one design; a first order of 10 pieces works. Some items have their own minimum, shown on their page. "
                      "Some designs show a price. For the others, tap Add to list and send us the list on WhatsApp. We reply with the rate.")


def more_btn(n, noun):
    return f'<p class="more-w" hidden><button class="btn line" type="button">Show all {n} {e(noun)}</button></p>'


def old_design_groups():
    """the group ids designs.html had before 22 Dec (design pages and llms.txt link to them) -> the codes each one held"""
    old = {}
    add = lambda gid, codes: old.setdefault(gid, []).extend(codes)
    add(OW_GID, [x["code"] for x in OW])
    add("mango", [x["code"] for x in OW if ow_wood(x) == "mango"])
    add(BX_GID, [x["code"] for x in BX])
    for cat in lst_cats():
        add(lst_gid(cat), [x["code"] for x in LST if x["cat"] == cat])
    for gid, pre, title, line, items in MTO:
        add(gid, [f"{pre}-{i}" for i in range(MTO_START.get(gid, 1), MTO_START.get(gid, 1) + len(items)) if f"{pre}-{i}" not in MTO_HOLD])
        if gid == "painted":
            add(gid, [x["code"] for x in PXL])
    return old


def page_designs():
    skip = {p["slug"] for p in PRODUCTS} | {k for k, _ in DESIGNS}  # these have no design number and were never on this page
    by = {}
    for k, n, sp, h in CARDS:
        if k not in skip:
            by.setdefault(SUB_OF[sp], []).append((k, h.replace('<a class="p cc"', f'<a class="p cc" id="{k}"', 1) if f' id="{k}"' not in h else h))
    assert sum(len(v) for v in by.values()) == ALL_N, "designs.html must hold every design"
    anchors = {}
    for gid, codes in old_design_groups().items():
        if not codes:
            continue
        have = set(codes)
        gp = max(by, key=lambda g: sum(1 for k, _ in by[g] if k in have))
        first = next(k for k, _ in by[gp] if k in have)
        anchors.setdefault(gp, []).append(f'<span class="anc" id="g-{gid}" data-go="{first}"></span>')
    chips, groups = "", []
    for g, gp, subs in TAX:
        its = by.get(gp)
        if not its:
            continue
        n = len(its)
        its = pictured_first(its, lambda c: c[1])
        chips += f'<a href="#c-{gp}">{e(g)}<span>{n}</span></a>'
        more = more_btn(n, GROUP_NOUN[gp]) if n > 8 else ""
        groups.append(f'<section class="sec mto c8" id="c-{gp}"{" data-more=8" if n > 8 else ""}><div class="wrap">{"".join(anchors.get(gp, []))}\n<div class="hdr"><div><h2>{e(g)}</h2></div></div>\n<div class="grid four">{"".join(h for _, h in its)}</div>{more}\n</div></section>')
    resin_names = ", ".join(f'<a href="{p["slug"]}.html">{e(p["name"])}</a>' for p in PRODUCTS if p["cat"] == "resin")
    return head("Made to Order Trays, Bowls, Boards, Candle Stands | Woodkari",
                f"{ALL_N} designs made on order: mango wood trays, painted trays and bowls, resin bathroom sets and tableware, wooden boards, candle stands and inlay chests.",
                "designs.html", "m-og.jpg") + f"""<body>
{header('mto')}
<main id="main">
<section><div class="wrap mh">
<h1>Made on order.</h1>
<p>{ALL_N} designs. {HONEST} {DESIGNS_PRICE_LINE}</p>
<p><a href="resin-trays.html">Resin trays</a>: {resin_names}.</p>
<nav class="chips" aria-label="Kinds of pieces">{chips}</nav>
</div></section>
{chr(10).join(groups)}
<section class="end"><div class="wrap">
<h2>Not the one you want?</h2>
<p>Send us a picture of the piece, the size and how many. We reply on WhatsApp.</p>
<div class="row"><a class="btn pri" href="{e(wa(HELLO))}">{WA_ICON}Chat on WhatsApp</a><a class="btn line" href="mailto:{EMAIL}">{MAIL}{EMAIL}</a></div>
</div></section>
</main>
{footer()}
<script type="application/ld+json">{ORG_ONLY_LD}</script>
</body></html>
"""


# SEO 13 Dec: the words people search for, per category page (title, h1, meta). Every word is true of the pieces on that page (read 13 Dec).
CAT_SEO = {"trays": "Wooden, Resin, Painted and Inlay Trays", "resin-trays": "Resin Trays", "painted-trays": "Painted and Meena Trays",
           "inlay-trays": "Bone and Mother-of-Pearl Inlay Trays", "wooden-trays": "Wooden Trays",
           "tableware": "Tableware: Bowls, Boards and Coasters", "bowls": "Bowls and Platters", "boards": "Serving Boards", "coasters": "Coasters",
           "napkin-rings": "Napkin Rings", "cake-stands": "Cake Stands", "jars-and-jugs": "Jars and Jugs", "kitchen-and-bar": "Kitchen and Bar Pieces",
           "home-decor": "Home Decor: Candle Holders, Frames and Clocks", "candle-holders": "Candle Holders", "frames-and-mirrors": "Photo Frames and Mirrors",
           "clocks": "Wooden Clocks", "lamps": "Wooden Lamps", "decor-and-stands": "Decor Pieces and Stands",
           "boxes": "Jewellery, Tissue and Gift Boxes", "jewellery-boxes": "Jewellery Boxes", "tissue-boxes": "Tissue Boxes", "gift-and-storage-boxes": "Gift and Storage Boxes",
           "furniture": "Inlay Furniture: Chests and Coffee Tables", "inlay-chests": "Inlay Chests of Drawers", "tables-and-stools": "Bone Inlay Tables and Stools",
           "bathroom": "Bathroom Sets"}


def cat_title(seo):
    for t in (f"{seo}, Made to Order in India | Woodkari", f"{seo}, Made to Order | Woodkari", f"{seo} | Woodkari"):
        if len(t) <= TITLE_MAX:
            return t
    return seo


def crumb_ld(trail):
    """BreadcrumbList data: trail = [(name, page)], the last one is the page itself"""
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE}/{pg}"} for i, (n, pg) in enumerate(trail)]})


def cat_trail(slug):
    """Home > group page > type page, from TAX (a group with one type page has no middle step)"""
    for g, gp, subs in TAX:
        if slug == gp:
            return [("Home", ""), (g, gp + ".html")]
        for n, p in subs:
            if p == slug:
                return [("Home", "")] + ([(g, gp + ".html")] if len(subs) > 1 else []) + [(g if len(subs) == 1 else n, p + ".html")]
    return [("Home", "")]


def cat_page(slug, title, subs, group=None):
    """one category page. subs = the type pages whose pieces it lists. group = (group name, group page, [(type name, page, count)]) for the chips"""
    cards = pictured_first([(k, n, h) for k, n, sp, h in CARDS if sp in subs], lambda c: c[2])
    chips = ""
    gname, gp, ss, tot = group
    if len(ss) > 1:
        chips = '<nav class="chips" aria-label="Kinds of ' + e(gname.lower()) + '">' + f'<a href="{gp}.html"{" aria-current=true" if slug == gp else ""}>All<span>{tot}</span></a>' + "".join(
            f'<a href="{p}.html"{" aria-current=true" if slug == p else ""}>{e(n)}<span>{c}</span></a>' for n, p, c in ss) + "</nav>"
    first_img = re.search(r'img/([A-Za-z0-9_.-]+?)-?6?0?0?\.webp', cards[0][2])
    og = first_img.group(1) + ".webp" if first_img else ""
    crumb = f'<a href="./">Home</a> / ' + (f'<a href="{gp}.html">{e(gname)}</a> / ' if slug != gp and len(ss) > 1 else "") + e(title)
    n = len(cards)
    seo = CAT_SEO.get(slug, title)
    seo_s = seo[0] + seo[1:].lower()
    h1 = seo_s if len(seo_s) <= 26 else title  # a long name would fill a phone screen at this size; it goes in the line under the h1
    lead = "" if h1 == seo_s else seo_s + ". "
    noun = seo.split(":")[0].lower()
    desc = fit(f"{n} {'design' if n == 1 else 'designs'} of {noun}, made to order in India by Woodkari Exports. Bulk orders welcome; order or ask for a price on WhatsApp.",
               f"{n} {'design' if n == 1 else 'designs'} of {noun}, made to order in India. Order or ask for a price on WhatsApp.")
    coll = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": seo, "description": desc, "url": f"{SITE}/{slug}.html",
                       "isPartOf": {"@type": "WebSite", "name": "Woodkari", "url": SITE + "/"}, "numberOfItems": n})
    return head(cat_title(seo), desc, f"{slug}.html", og) + f"""<body>
{header(gp)}
<main id="main">
<section><div class="wrap mh">
<p class="crumb" style="padding-top:0">{crumb}</p>
<h1>{e(h1)}</h1>
<p>{e(lead)}{n} {"piece" if n == 1 else "pieces"}. {HONEST} {"GST and delivery extra." if gp == "furniture" else "Ask us about delivery, unless the product page says it is included."}</p>
{chips}
</div></section>
<section class="sec cat c24" id="list"{" data-more=24" if n > 24 else ""}><div class="wrap">
<div class="grid four">{"".join(h for _, _, h in cards)}</div>{more_btn(n, title.lower() if re.search("trays|boxes|bowls|boards|coasters|holders|stands|sets|chests|rings|lamps|clocks|mirrors|jugs", title.lower()) else "pieces") if n > 24 else ""}
</div></section>
<section class="end"><div class="wrap">
<h2>Not the one you want?</h2>
<p>Send us a picture of the piece, the size and how many. We reply on WhatsApp.</p>
<div class="row"><a class="btn pri" href="{e(wa(HELLO))}">{WA_ICON}Chat on WhatsApp</a><a class="btn line" href="mailto:{EMAIL}">{MAIL}{EMAIL}</a></div>
</div></section>
</main>
{footer()}
<script type="application/ld+json">{ORG_ONLY_LD}</script>
<script type="application/ld+json">{coll}</script>
<script type="application/ld+json">{crumb_ld(cat_trail(slug))}</script>
</body></html>
"""


def category_pages():
    out = {}
    for g, gp, ss, tot in menu_tree():
        grp = (g, gp, ss, tot)
        if len(ss) == 1:
            out[ss[0][1] + ".html"] = cat_page(ss[0][1], g, [ss[0][1]], grp)
            continue
        out[gp + ".html"] = cat_page(gp, g, [p for _, p, _ in ss], grp)
        for n, p, c in ss:
            out[p + ".html"] = cat_page(p, n, [p], grp)
    return out


TERMS_SINGLE = [
    "Every piece is made to order. We start making it once you have ordered and paid, by UPI or card. " + ADV_RULE + " For a piece above ₹10,000, such as furniture, a 50% advance, and the rest before dispatch. We tell you the making time on WhatsApp.",
    "You can cancel for free until we start making. Once making has started, the order cannot be cancelled.",
    "Each piece is made for you, so we do not take returns for a change of mind.",
    "If a piece arrives damaged or is not what you ordered, tell us on WhatsApp within 48 hours of delivery, with an uncut unboxing video and photos. We replace it, or return your money if we cannot replace it. We pay the shipping for this.",
    "Handmade pieces differ a little: wood grain and colour change from piece to piece. This is not a defect.",
    "Ask us about delivery on WhatsApp. Where the price includes delivery, the product page says so.",
]
TERMS_FIRST = [  # D-1050 (owner, 25 Dec); no day count for the balance
    "A first order may be 10 pieces of one design.",
    "On a first order of 10 to 24 pieces of a design, you pay the courier. Where a pack is sold online with delivery included, its page still applies.",
]
TERMS_BULK = [
    BULK_PAY,
    "If you cancel before making starts, we return your advance. Once making has started, the advance is not returned, because the pieces are made for you.",
    "If pieces arrive damaged, tell us within 48 hours of delivery, with an uncut unboxing video and photos. We replace them in your next lot, or give you a credit.",
    "Delivery is at your cost, quoted before dispatch.",
    "Our price is valid for 15 days from our message.",
]


def page_terms():
    """Order terms (owner 18 Nov: "dekho baaki log kya karte hain"; research in agency-research businesses/woodkari/site/order_terms_research_18nov.md)."""
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    return head("Order Terms | Woodkari, India",
                "How ordering works at Woodkari: payment, cancellation, damage and delivery, for first orders and bulk orders.",
                "terms.html", "room-front.jpg") + f"""<body>
{header('terms')}
<main id="main">
<section class="sec"><div class="wrap terms">
<h1>Order terms</h1>
<p>Short and simple. If anything is unclear, ask us on WhatsApp.</p>
<h2>First orders</h2>
<ol>{li(TERMS_FIRST)}</ol>
<h2>Orders under 25 pieces</h2>
<ol>{li(TERMS_SINGLE)}</ol>
<h2>Bulk orders, 25 pieces or more of one design</h2>
<ol>{li(TERMS_BULK)}</ol>
<div class="row"><a class="btn pri" href="{e(wa(HELLO))}">{WA_ICON}Ask on WhatsApp</a></div>
</div></section>
</main>
{footer()}
</body></html>"""


def policy_page(title, desc, path, h1, intro, sections, extra="", trust=False):
    body = "".join(f"<h2>{e(h)}</h2>" + (f"<ol>{''.join('<li>' + e(x) + '</li>' for x in xs)}</ol>" if isinstance(xs, list) else f"<p>{e(xs)}</p>") for h, xs in sections)
    return head(title, desc, path, "room-front.jpg") + f"""<body>
{header('terms')}
<main id="main">
<section class="sec"><div class="wrap terms">
<h1>{e(h1)}</h1>
<p>{e(intro)}</p>
{body}{extra}
<div class="row"><a class="btn pri" href="{e(wa(HELLO))}">{WA_ICON}Ask on WhatsApp</a></div>
</div></section>{chr(10) + registered_html() if trust else ""}
</main>
{footer()}
</body></html>"""


def page_privacy():
    return policy_page("Privacy Policy | Woodkari, India", "What Woodkari collects when you order, why, and how to ask us to delete it.", "privacy.html",
        "Privacy policy", "This page says what we collect when you contact or order from Woodkari Exports, and what we do with it.",
        [("What we collect", ["Your name, phone number and delivery address.", "The messages you send us on WhatsApp or by email, including pictures and videos you send for a damage claim.", "Online payments are processed by Razorpay; we receive your name, phone, email and delivery address from the payment page, never your card or bank details."]),
         ("How we use it", ["We use your details to make, deliver and support your order.", "This site also uses Google Analytics and the Meta pixel to count visits and to measure our ads.", "We also use the Google Ads tag. It loads on every page of this site, so Google can see visits, not only visits from our ads. When a visitor taps a WhatsApp button here, Google records that tap as a WhatsApp click. Google counts it toward our Google ads only when the visitor came to this site from one of those ads. This tells us how many ad visitors tap WhatsApp. It does not read your WhatsApp messages.", "If you add designs to My list, the designs, the numbers and the city you type are saved in your own browser, so they are there when you come back. We see them only if you send us the message. Clear list removes the designs; clearing this site's data in your browser removes the city too.", "We do not sell your details to anyone."]),
         ("Delete your details", "To have your details deleted, message us on WhatsApp " + WA_PRINTED + " or write to " + EMAIL + ".")])


def page_refund():
    return policy_page("Refund and Cancellation | Woodkari, India", "How cancellation, returns and damage claims work at Woodkari, for small and bulk orders.", "refund-cancellation.html",
        "Refund and cancellation", "Short and simple. The full order terms are on the Order terms page.",
        [("Orders under 25 pieces", [TERMS_SINGLE[1], TERMS_SINGLE[2], TERMS_SINGLE[3]]),
         ("Bulk orders, 25 pieces or more of one design", [TERMS_BULK[1], TERMS_BULK[2]])])


def page_shipping():
    return policy_page("Shipping and Delivery | Woodkari, India", "How delivery works at Woodkari: small and bulk orders.", "shipping.html",
        "Shipping and delivery", "Every piece is made to order. We tell you the making time on WhatsApp.",
        [("Orders under 25 pieces", ["For products sold with a price that includes delivery (a pack), the price shown includes delivery in India.", TERMS_SINGLE[5], TERMS_SINGLE[3]]),
         ("Bulk orders, 25 pieces or more of one design", [TERMS_BULK[0], TERMS_BULK[3], TERMS_BULK[2]])])


def page_contact():
    return policy_page("Contact Us | Woodkari, India", "How to reach Woodkari Exports: WhatsApp and email.", "contact.html",
        "Contact us", "Woodkari Exports, Sambhal, Uttar Pradesh, India.",
        [("WhatsApp", WA_PRINTED), ("Email", EMAIL)], trust=True)


def page_about():
    return policy_page("About Woodkari | India", "Woodkari Exports makes wooden and resin trays and boxes in India.", "about.html",
        "About Woodkari", "Woodkari Exports is a maker of wooden and resin trays and boxes in India.",
        [("What we make", "We make wooden trays and boxes. We cut the wood on a CNC router, engrave by laser and finish the wooden pieces by hand. Our resin trays are made with other makers near our workshop."),
         ("Who we make for", "We take bulk orders from hotels, gifting companies and shops. A first order of 10 pieces of one design works. Orders start on WhatsApp or by email.")], trust=True)


def page_bulk():
    msg = "Hello Woodkari, I want a bulk price.\nCompany:\nPiece and quantity:\nCity: "
    return head("Wholesale & Bulk Trays and Boxes, from 25 | Woodkari, India",
                "Trays and boxes in bulk from 25 pieces of one design, made in India for hotels, gifting companies, shops and importers. Name or logo by laser from 50.",
                "bulk.html", "room-front.jpg") + f"""<body>
{header('bulk')}
<main id="main">
<section><div class="wrap bh">
<div>
<h1>Bulk orders, from 25 pieces.</h1>
<p>We have done this work since 2008. For hotels, gifting companies, shops and importers: tell us the piece and the number, and we send the price on WhatsApp.</p>
<div class="row"><a class="btn pri" href="{e(wa(msg))}">{WA_ICON}Ask on WhatsApp</a><a class="btn line" href="mailto:{EMAIL}?subject=Bulk%20order">{MAIL}Email us</a></div>
</div>
<div class="fig"><img src="{UP}img/bulk-hero.webp" alt="Mango wood room tray with two cups of tea on a wooden table" width="1200" height="744"><span class="tag">Design picture</span></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>What we make in bulk</h2><p>{HONEST}</p></div></div>
<div class="grid four">
<a class="p" href="navy-ivory-floral-tray.html"><div class="ph"><img src="{UP}img/navy-front-600.webp" alt="Navy and ivory floral resin tray" width="600" height="600" loading="lazy"></div><h3>Resin trays</h3><p class="sh">Made to order in India</p></a>
<a class="p" href="{e(wa("Hello Woodkari, I am asking about engraved serving boards.\nCompany:\nQuantity: "))}"><div class="ph"><img src="{UP}img/d-engraved-600.webp" alt="Wooden serving board with a logo engraved, design picture" width="600" height="600" loading="lazy"></div><h3>Engraved serving boards</h3><p class="sh">Your logo by laser, from 50</p></a>
</div>
</div></section>

<section class="band stone"><div class="wrap split" style="align-items:start">
<div>
<h2>Terms</h2>
<ul class="facts" style="margin-top:26px">
<li><b>Minimum</b><span>Most designs: 25 pieces of one design; some have a different minimum, shown on their design page or ask us</span></li>
<li><b>Size</b><span>Made to order; sizes on request</span></li>
<li><b>Name or logo</b><span>By laser, from 50 pieces of one design</span></li>
<li><b>Making time</b><span>Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you</span></li>
<li><b>Payment</b><span>{BULK_PAY}</span></li>
<li><b>Delivery</b><span>At the buyer's cost, quoted before dispatch</span></li>
</ul>
</div>
<div>
<h2>How it starts</h2>
<ol class="steps">
<li><b>Send the piece and the number</b><span>On WhatsApp or by mail, with your city.</span></li>
<li><b>We send the price</b><span>A 50% advance starts the order.</span></li>
<li><b>Made and sent</b><span>Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100.</span></li>
</ol>
<div class="row"><a class="btn pri" href="{e(wa(msg))}">{WA_ICON}Discuss your order</a></div>
</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>For trade buyers</h2><p>Shops, hotels, gifting companies and importers: what we make, sizes, terms and how to ask for a quote.</p></div></div>
<div class="row">{"".join(f'<a class="btn line" href="{t["slug"]}.html">{e(t["kind"].capitalize())}{ARROW}</a>' for t in TRADE)}<a class="btn line" href="wholesale-mdf-boxes.html">MDF and gift boxes{ARROW}</a></div>
</div></section>

<section class="sec" id="questions"><div class="wrap split" style="align-items:start">
<div><h2>Questions buyers ask</h2><p class="lead">Not here? Ask us on WhatsApp.</p></div>
{faq_html()}
</div></section>
</main>
{footer()}
<script type="application/ld+json">{ORG_ONLY_LD}</script>
</body></html>
"""


# Trade pages (22 Dec, owner's list job 20): one English page each for trays, boxes and bowls, for shops, hotels, gifting companies
# and buyers abroad. Every line repeats what the site or the listing rows already say; no price, certificate or export claim.
TRADE = [
    dict(slug="wholesale-trays", kind="trays", subs=["wooden-trays", "resin-trays", "inlay-trays", "painted-trays"], cat="trays.html",
         title="Wholesale Wooden, Resin and Inlay Trays | Woodkari India",
         desc="Trays made to order in India by Woodkari Exports for shops, hotels, gifting companies and importers: mango wood, resin, bone inlay, painted. From 25 pieces.",
         h1="Trays for trade buyers.",
         lead="We make trays to order in India for shops, hotels, gifting companies and importers. Send the design, the size and the number, and we reply with the price and the making time.",
         what=[("Wooden trays", "Mango wood, cut on a CNC router and finished by hand. Other woods on request."),
               ("Resin trays", "Resin on wood or MDF, made with other makers near our workshop."),
               ("Inlay trays", "Bone inlay and mother-of-pearl inlay on wood or MDF."),
               ("Painted trays", "Painted, meena (enamel) and printed trays on wood or MDF.")]),
    dict(slug="wholesale-boxes", kind="boxes", subs=["gift-and-storage-boxes", "jewellery-boxes", "tissue-boxes"], cat="boxes.html",
         title="Wholesale Wooden and Bone Inlay Boxes | Woodkari India",
         desc="Boxes made to order in India by Woodkari Exports: bone inlay, mango wood, resin and mother-of-pearl; gift, jewellery and tissue boxes. From 25 pieces.",
         h1="Boxes for trade buyers.",
         lead="We make boxes to order in India for shops, hotels, gifting companies and importers. Send the design, the size and the number, and we reply with the price and the making time.",
         what=[("Bone inlay boxes", "Bone inlay on wood, in black and white and in dyed colours."),
               ("Wooden boxes", "Mango wood and other wood; laser-cut MDF for some designs."),
               ("Resin boxes", "Resin on MDF or wood."),
               ("Mother-of-pearl boxes", "Mother-of-pearl inlay on wood or MDF.")]),
    dict(slug="wholesale-bowls", kind="bowls", subs=["bowls"], cat="bowls.html",
         title="Wholesale Wooden and Resin Bowls | Woodkari India",
         desc="Bowls and platters made to order in India by Woodkari Exports: mango wood, poured resin and enamel print. Most designs from 25 pieces.",
         h1="Bowls for trade buyers.",
         lead="We make bowls and platters to order in India for shops, hotels, gifting companies and importers. Send the design, the size and the number, and we reply with the price and the making time.",
         what=[("Wooden bowls", "Mango wood, finished by hand."),
               ("Resin bowls", "Poured resin, or resin on wood."),
               ("Printed bowls", "Mango wood with an enamel print.")]),
    # 23 Dec (owner's 20 new jobs, no. 17): the first items of the cheap-goods sheet that had no trade page yet (plain bowls have one).
    # picks = pictures made from words (N100, NP: ai_guess_audit_3dec.md; SB: D-543) or UZ maker's own (D-758). N100-029's page is off (F212).
    # No picture here for OW-36 (OPEN_WORK A656) and WB-1..7 (D-204): their rows are text links only.
    dict(slug="wholesale-spice-boxes", kind="spice boxes", crumb="Spice boxes", cat="gift-and-storage-boxes.html", cat_label="See all gift and storage boxes", image="m-sb-026-b.webp",
         title="Wholesale Wooden Spice Boxes, Masala Dabba | Woodkari India",
         desc="Wooden spice boxes (masala dabba) made to order in India for shops, hotels and importers: 4, 9 or 12 compartments, glass or wooden lid. From 25 pieces.",
         h1="Wooden spice boxes for trade buyers.",
         lead="We make wooden spice boxes, also called masala boxes or masala dabba, to order in India for kitchen shops, hotels, gifting companies and importers. Send the design, the size and the number, and we reply with the price and the making time.",
         what=[("Nine compartments, glass lid", "Mango wood, square, 8 × 8 × 3 in. For spices, dry fruit or small items."),
               ("Partitions, wooden lid", "Mango wood, square, 8 × 8 × 3 in."),
               ("Masala box with spoon", "Hinged wooden lid, 12 compartments and a wooden spoon."),
               ("Carved round box", "Carved wooden lid, four compartments."),
               ("Spice jars on a tray", "Three wooden jars with lids, on a tray.")],
         picks=["SB-026", "SB-027"],
         sizes=["OW-36"],
         terms={"Making time": "About 20 days for 25 to 50 pieces and 20 to 30 days for 100."},
         faq=[("Can the number of compartments change?", "Send us the number of compartments and the size you want. We tell you if we can make it, and the price."),
              ("Which wood do you use?", "Mango wood for the nine-compartment box and the box with partitions. For the others, ask us."),
              ("Can our name go on the box?", "Yes, by laser on the wood, from 50 pieces of one design.")]),
    dict(slug="wholesale-chopping-boards", kind="chopping boards", crumb="Chopping boards", cat="boards.html", cat_label="See all serving boards", image="m-n100-074-a.webp",
         title="Wholesale Wooden Chopping & Cutting Boards | Woodkari India",
         desc="Wooden chopping, cutting and serving boards made to order in India: mango wood, round, rectangular or engraved. Your logo by laser from 50. From 25 pieces.",
         h1="Wooden chopping boards for trade buyers.",
         lead="We make wooden chopping, cutting and serving boards to order in India for kitchen shops, hotels, gifting companies and importers. Send the design, the size and the number, and we reply with the price and the making time.",
         what=[("Rectangular boards", "Mango wood, polished, with a hole for hanging."),
               ("Round boards", "Mango wood, with a handle."),
               ("Serving boards with a handle", "Mango wood; other woods on request."),
               ("Engraved boards", "Flowers, leaves or your logo, engraved by laser."),
               ("Shaped and decorated boards", "Fish shape or bone inlay ends.")],
         picks=["N100-074", "N100-076", "N100-078", "UZ-098"],
         sizes=["N100-074", "OW-08", ("Engraved wooden board", "About 14 × 9 in", "Wood, engraved by laser", "WB-1")],
         terms={"Making time": "About 20 days for 25 to 50 pieces and 20 to 30 days for 100."},
         faq=[("Can you engrave our logo?", "Yes, by laser, from 50 pieces of one design. Send the logo with your message."),
              ("Which wood are the boards made of?", "Most board designs here are mango wood; we confirm the wood with your quote. Other woods on request."),
              ("Can we choose the size and the thickness?", "Yes, every board is made to order. Send the length, the width and the thickness."),
              ("Can we order different shapes together?", "Yes. The minimum is counted for each design: 25 pieces.")]),
    dict(slug="wholesale-photo-frames", kind="photo frames", crumb="Photo frames", cat="frames-and-mirrors.html", cat_label="See all frames and mirrors", image="m-np-12-a.webp",
         title="Wholesale Wooden and Bone Inlay Photo Frames | Woodkari",
         desc="Photo frames made to order in India for shops, hotels and importers: plain wood, carved, bone inlay, mother-of-pearl, resin. Most from 25 pieces.",
         h1="Wooden photo frames for trade buyers.",
         lead="We make wooden and inlay photo frames, also called picture frames, to order in India for home decor shops, hotels, gifting companies and importers. Send the design, the photo size and the number, and we reply with the price and the making time.",
         what=[("Plain wooden frames", "Natural or oak-look wood, or MDF. For a table or a wall."),
               ("Carved frames", "Flower patterns carved into the wood."),
               ("Bone inlay frames", "Black and white or blue patterns; single frames and sets of three."),
               ("Mother-of-pearl frames", "Mother-of-pearl with a dark wood border."),
               ("Resin and painted frames", "Wood with resin, or painted MDF.")],
         picks=["NP-12", "N100-083", "N100-089", "SB-088", "SB-089", "UZ-002", "UZ-009"],
         sizes=[("Wooden table photo frame, oak look", "5 × 7 in", "Wood, oak look", "NP-12"), ("Wooden wall photo frame, natural finish", "8 × 12 in", "Wood, natural finish", "NP-11"),
                "N100-083", "N100-089", "N100-084", "N100-080"],
         terms={"Minimum order": "Most frames: 25 pieces of one design. Two plain frames, NP-11 and NP-12: 500 pieces.",
                "Making time": "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Inlay and resin pieces: we tell you when you ask."},
         faq=[("Which size should we send?", "The size of the photo, such as 5\u00a0×\u00a07 in. We confirm the outside size of the frame with the price."),
              ("Do frames come with glass and a stand?", "Tell us if the frame is for a table or a wall, and if you need glass. We write what is included when we send the price."),
              ("What is the minimum for a plain wooden frame?", "The plain frame N100-083 starts at 25 pieces. NP-11 and NP-12 start at 500."),
              ("Do you make sets?", "Yes. The blue bone inlay design is a set of three. NP-11 is sold in packs of 2 to 4.")]),
]
TRADE_TERMS = [
    ("Minimum order", "Most designs: 25 pieces of one design. Some sets have a higher minimum; the design page shows it."),
    ("Size", "Made to order; sizes on request. Send the size you need."),
    ("Name or logo", "By laser, on wooden pieces, from 50 pieces of one design."),
    ("Making time", "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you when you ask."),
    ("Samples", "Ask us; we tell you what a sample costs. A sample takes 7 to 14 days."),
    ("Payment", BULK_PAY),
    ("Delivery", "At the buyer's cost, quoted before dispatch. Outside India: tell us your country and we reply with what we can do."),
]


def trade_sizes(subs, n=8):
    """(name, size, material, page) of listed designs in these type pages whose size is printed with a number"""
    out = []
    for it in LST:
        if sub_of(it["code"], it["name"], it["cat"]) in subs and re.search(r"\d", it["size"]) and mto_page(it["code"]) in TRADE_PAGES_OK:
            out.append((it["name"], it["size"], it["material"], mto_page(it["code"])))
    return out[:n]


TRADE_PAGES_OK = set()  # filled in main(): the design pages that are built
TRADE_GRID_MIN = 4  # F354: fewer pictures than this look like an empty shop: no grid, only the link (not filled with other pictures, D-758)


def page_trade(t):
    mine = [(k, h) for k, n, sp, h in CARDS if sp in t.get("subs", ())]
    total = len(mine)
    # pictures: only UZ maker's own photos (D-758, "only OUR pictures"); other design pictures and the four resin tray photos stay off these pages (D-404, D-811)
    pick = [h for k, h in mine if k.startswith("UZ-") and k not in PIC_OFF]
    cards = [re.sub(r'<p class="pr[^"]*">.*?</p>', "", h, flags=re.S) for h in pick[:8]]  # no prices on trade pages
    sizes = trade_sizes(t.get("subs", ()))
    # one line per design, the whole row a link (44 px+ tap area); a long name would not fit the narrow label column of .facts on a phone
    if t.get("picks"):  # pages of one kind (23 Dec): a hand-picked list of designs and sizes in place of a whole type page
        cards = [re.sub(r'<p class="pr[^"]*">.*?</p>', "", CARD_BY[c][2], flags=re.S) for c in t["picks"]]
        cards = pictured_first(cards)
        by = {x["code"]: x for x in OW + LST}
        sizes = [(x[0], x[1], x[2], mto_page(x[3])) if isinstance(x, tuple) else
                 (by[x]["name"], by[x]["size"], by[x].get("material") or "Mango wood", mto_page(x)) for x in t["sizes"]]
    new_terms = dict(TRADE_TERMS)
    new_terms.update(t.get("terms", {}))
    designs_line = "Ask for the price on any of them." if t.get("picks") else f"Designs from our makers. {total} designs in all; ask for the price on any of them."
    others = "Some designs are made with other makers." if t.get("picks") else "Our resin trays are made with other makers near our workshop."
    show_grid = bool(t.get("picks")) or len(cards) >= TRADE_GRID_MIN  # F354: type pages only; hand-picked pages keep their pictures (D-1010)
    faq = ("" if not t.get("faq") else '<section class="sec" id="questions"><div class="wrap split" style="align-items:start">\n<div><h2>Questions buyers ask</h2><p class="lead">Not here? Ask us by email or on WhatsApp.</p></div>\n<div class="faq">'
           + "".join(f'<details name="faq"><summary>{e(q)}{PLUS}</summary><p>{e(a)}</p></details>' for q, a in t["faq"]) + "</div>\n</div></section>\n\n")
    size_rows = "".join(f'<li><a href="{pg}"><b>{e(nm)}</b><span>{e(sz)} · {e(mat)}</span></a></li>' for nm, sz, mat, pg in sizes)
    msg = f"Hello Woodkari, I want a quote for {t['kind']}.\nCompany:\nCountry and city:\nDesign:\nSize:\nQuantity: "
    mail = f"mailto:{EMAIL}?subject=" + urllib.parse.quote(f"Quote for {t['kind']}") + "&body=" + urllib.parse.quote("Company:\nCountry and city:\nDesign (link or photo):\nSize:\nQuantity:\nName or logo (yes/no):\n")
    crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Bulk orders", "item": f"{SITE}/bulk.html"},
        {"@type": "ListItem", "position": 3, "name": t["h1"].rstrip("."), "item": f"{SITE}/{t['slug']}.html"}]})
    return head(t["title"], t["desc"], t["slug"] + ".html", t.get("image", "bulk-hero.webp")) + f"""<body>
{header('bulk')}
<style>.facts.sz li{{display:block;padding:0}}.facts.sz a{{display:block;min-height:44px;padding:12px 0;color:inherit;text-decoration:none}}.facts.sz a b{{display:block;color:var(--ink);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}}.facts.sz a span{{display:block;margin-top:2px}}</style>
<main id="main">
<section><div class="wrap mh">
<p class="crumb" style="padding-top:0"><a href="./">Home</a> / <a href="bulk.html">Bulk orders</a> / {e(t['kind'].capitalize())}</p>
<h1>{e(t['h1'])}</h1>
<p>{e(t['lead'])}</p>
<div class="row"><a class="btn pri" href="{e(mail)}">{MAIL}Ask for a quote by email</a><a class="btn line" href="{e(wa(msg))}">{WA_ICON}Ask on WhatsApp</a></div>
</div></section>

<section class="band stone"><div class="wrap split" style="align-items:start">
<div>
<h2>What we make</h2>
<ul class="facts" style="margin-top:26px">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in t["what"])}</ul>
</div>
<div>
<h2>Sizes on our designs</h2>
<ul class="facts sz" style="margin-top:26px">{size_rows}</ul>
<p class="lead" style="margin-top:18px">Every piece is made to order, so other sizes can be made.</p>
</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>{"Some of our designs" if show_grid else "Our designs"}</h2><p>{designs_line} {HONEST}</p></div></div>
{('<div class="grid' + ("" if t.get("picks") and len(cards) % 4 else " four") + '">' + "".join(cards) + "</div>") if show_grid else ""}
<div class="row" style="margin-top:22px"><a class="btn line" href="{t['cat']}">{t.get('cat_label') or f'See all {total} designs'}{ARROW}</a></div>
</div></section>

<section class="band stone"><div class="wrap split" style="align-items:start">
<div>
<h2>Trade terms</h2>
<ul class="facts" style="margin-top:26px">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in new_terms.items())}</ul>
</div>
<div>
<h2>How to ask for a quote</h2>
<ol class="steps">
<li><b>Send the design and the number</b><span>A link to the design or a photo, the size, the quantity, your country and city, and whether you want your name or logo on it.</span></li>
<li><b>We send the price</b><span>With the making time and the delivery cost.</span></li>
<li><b>Made and sent</b><span>A 50% advance starts the order. The rest is paid after the goods reach you; for bone inlay pieces and furniture, before dispatch.</span></li>
</ol>
<div class="row"><a class="btn pri" href="{e(mail)}">{MAIL}Email {EMAIL}</a></div>
</div>
</div></section>

<section class="sec" id="workshop"><div class="wrap ws">
<div><h2>The workshop</h2></div>
<div>
<p class="lead">Woodkari is a workshop in India, at work since 2008. Normally 15 to 20 people work on our orders. We cut the wood on a CNC router, engrave by laser and finish our wooden pieces by hand. {others}</p>
</div>
<div class="ws-media">
<figure><img src="{UP}img/workshop-1-800.webp" alt="Hands fitting a nine-compartment wooden box frame in our workshop" width="800" height="450" loading="lazy" decoding="async"></figure>
<figure><img src="{UP}img/workshop-2-800.webp" alt="Joining planks in our workshop" width="800" height="450" loading="lazy" decoding="async"></figure>
<figure><img src="{UP}img/workshop-3-800.webp" alt="Wood held at a belt-driven wheel in our workshop" width="800" height="535" loading="lazy" decoding="async"></figure>
</div>
</div></section>

{faq}<section class="end"><div class="wrap">
<h2>Tell us what you need.</h2>
<p>The design, the size and how many. We reply by email or on WhatsApp.</p>
<div class="row"><a class="btn pri" href="{e(mail)}">{MAIL}{EMAIL}</a><a class="btn line" href="{e(wa(msg))}">{WA_ICON}Chat on WhatsApp</a></div>
</div></section>
</main>
{footer()}
<script type="application/ld+json">{ORG_ONLY_LD}</script>
<script type="application/ld+json">{crumb}</script>
</body></html>
"""


# MDF and gift boxes (24 Dec, task site-2): live designs only, no price, no size claim; foil, foam and size are "ask us" until a maker says yes.
MDF_CODES = ["UZ-168", "N100-028", "N100-030", "N100-031"]
DRY_CODES = ["N100-093"]


def page_mdf():
    nopr = lambda k: re.sub(r'<p class="pr[^"]*">.*?</p>', "", CARD_BY[k][2], flags=re.S)
    keys = {k.upper(): k for k in CARD_BY}
    grid = lambda codes: "".join(pictured_first([nopr(keys[c]) for c in codes if c in keys]))
    what = [("MDF boxes", "Laser-cut MDF, shell or mother-of-pearl inlay on MDF, for some designs."),
            ("Resin boxes", "Resin on MDF."),
            ("Gift boxes", "Resin on wood or MDF."),
            ("Dry fruit", "Jar sets for dry fruit and sweets."),
            ("Print, foil, foam", "Ask us. Tell us what you want and we reply after checking with our makers.")]
    terms = [("Minimum order", "25 pieces of one design."),
             ("Size", "Ask us. Send the size you need and we tell you if it can be made."),
             ("Making time", "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you when you ask. After the order is confirmed; then the courier."),
             ("Samples", "Ask us; we tell you what a sample costs. A sample takes 7 to 14 days."),
             ("Payment", BULK_PAY),
             ("Delivery", "At the buyer's cost, quoted before dispatch.")]
    msg = "Hello Woodkari, I want a quote for MDF / gift boxes.\nSize:\nNumber of pieces:\nCity:\nPrint or foil wanted:\nDesign:"
    mail = f"mailto:{EMAIL}?subject=" + urllib.parse.quote("Quote for MDF / gift boxes") + "&body=" + urllib.parse.quote("Size:\nNumber of pieces:\nCity:\nPrint or foil wanted:\nDesign (link or photo):\n")
    crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": "Bulk orders", "item": f"{SITE}/bulk.html"},
        {"@type": "ListItem", "position": 3, "name": "MDF and gift boxes", "item": f"{SITE}/wholesale-mdf-boxes.html"}]})
    return head("Wholesale MDF Boxes and Gift Boxes | Woodkari India",
                "MDF boxes, gift boxes and dry fruit jar sets made to order in India by Woodkari Exports. From 25 pieces. Ask for a quote on WhatsApp or by email.",
                "wholesale-mdf-boxes.html", "bulk-hero.webp") + f"""<body>
{header('bulk')}
<main id="main">
<section><div class="wrap mh">
<p class="crumb" style="padding-top:0"><a href="./">Home</a> / <a href="bulk.html">Bulk orders</a> / MDF and gift boxes</p>
<h1>MDF boxes and gift boxes, in bulk.</h1>
<p>Made to order in India, from 25 pieces of one design. Send the size, the number of pieces, your city and the print or foil you want.</p>
<div class="row"><a class="btn pri" href="{e(wa(msg))}">{WA_ICON}Ask for a quote on WhatsApp</a><a class="btn line" href="{e(mail)}">{MAIL}Ask by email</a></div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>MDF and gift boxes</h2><p>{HONEST}</p></div></div>
<div class="grid four">{grid(MDF_CODES)}</div>
</div></section>

<section class="sec"><div class="wrap">
<div class="hdr"><div><h2>Dry fruit</h2><p>Design picture. It shows wooden jars; tell us the box, jar and base you want. For a dry fruit box with sections, send us a photo and we reply.</p></div></div>
<div class="grid four">{grid(DRY_CODES)}</div>
</div></section>

<section class="band stone"><div class="wrap split" style="align-items:start">
<div>
<h2>What to ask us for</h2>
<ul class="facts" style="margin-top:26px">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in what)}</ul>
</div>
<div>
<h2>Trade terms</h2>
<ul class="facts" style="margin-top:26px">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in terms)}</ul>
</div>
</div></section>

<section class="end"><div class="wrap">
<h2>Tell us what you need.</h2>
<p>Size, number of pieces, city, and print or foil if you want it.</p>
<div class="row"><a class="btn pri" href="{e(wa(msg))}">{WA_ICON}Chat on WhatsApp</a><a class="btn line" href="{e(mail)}">{MAIL}{EMAIL}</a></div>
</div></section>
</main>
{footer()}
<script type="application/ld+json">{ORG_ONLY_LD}</script>
<script type="application/ld+json">{crumb}</script>
</body></html>
"""


def page_404():
    """GitHub Pages serves this for any missing address, at any depth: <base> keeps the relative links working"""
    base = "/" if OUT == "." else f"/{OUT}/"
    h = head("Page not found | Woodkari", "This page is not on the Woodkari site.", "404.html", "bulk-hero.webp")
    h = h.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<base href="{base}">\n<meta name="robots" content="noindex">', 1)
    return h + f"""<body>
{header('404').replace('href="#main"', 'href="404.html#main"')}
<main id="main">
<section class="sec"><div class="wrap terms">
<h1>This page is not here.</h1>
<p>The link may be old. Look through the designs, or ask us.</p>
<div class="row"><a class="btn pri" href="designs.html">See the designs</a><a class="btn line" href="bulk.html">Bulk orders</a><a class="btn line" href="{e(wa(HELLO))}">{WA_ICON}Ask on WhatsApp</a></div>
</div></section>
</main>
{footer()}
</body></html>
"""


LLMS_SIZE_RE = re.compile(r"\d\s*(?:[LWH]\b\s*)?(?:in\b|inch|cm\b|mm\b|×|x\s*\d)")


def llms_kinds(pages):
    """one line per group of designs.html, counted from the built pieces: designs, prices shown on the cards, sizes printed on the design pages"""
    skip = {p["slug"] for p in PRODUCTS} | {k for k, _ in DESIGNS}  # not on designs.html (same rule as page_designs)
    out = []
    for g, gp, subs in TAX:
        its = [(k, sp, h) for k, _, sp, h in CARDS if k not in skip and SUB_OF[sp] == gp]
        if not its:
            continue
        n = len(its)
        priced = sum('<p class="pr">' in h for _, _, h in its)
        sized = sum(bool(LLMS_SIZE_RE.search(re.sub(r"<[^>]+>", " ", pages[mto_page(k)].split("<main", 1)[1].split("<h2>More ", 1)[0]))) for k, _, _ in its)
        types = ", ".join(f"[{name}]({SITE}/{page}.html)" for name, page in subs if any(sp == page for _, sp, _ in its))
        price = f"Price shown for {priced}; for the other {n - priced}, ask on WhatsApp with the design number." if priced < n else "Price shown for each."
        if not priced:
            price = "No price shown; ask on WhatsApp with the design number."
        out.append(f"- [{g}]({SITE}/designs.html#c-{gp}): {n} designs. {price} Size in numbers on the design page for {sized} of them. Kinds: {types}.")
    return out


def llms_txt(pages=None):
    """/llms.txt (seo_plan_16nov.md row 24): plain facts that the site already prints, and links to the main pages. Linked from nowhere."""
    def price(p):
        return bulk_line(p["slug"]) if p.get("bulk_only") else rupee(p["price"]) + (f" / {p['unit']}" if p.get("unit") else "")
    terms = [("Minimum", "Most designs: 25 pieces of one design; some have a different minimum, shown on their design page or ask us"),
             ("Size", "Made to order; sizes on request"), ("Name or logo", "By laser, from 50 pieces of one design"),
             ("Making time", "Wooden pieces: about 20 days for 25 to 50 pieces and 20 to 30 days for 100. Resin pieces: we tell you"),
             ("Payment", BULK_PAY), ("Delivery", "At the buyer's cost, quoted before dispatch")]
    L = ["# Woodkari Exports", "",
         "> Woodkari Exports, Sambhal, Uttar Pradesh. Wooden and resin trays and boxes, making since 2008. Bulk orders from 25 pieces; a first order of 10 pieces of one design works.", "",
         "Woodkari is a workshop in India, at work since 2008. Normally 15 to 20 people work on our orders. We cut the wood on a CNC router, engrave by laser and finish our wooden pieces by hand. Our resin trays are made with other makers near our workshop.", "",
         "Hotels, gifting companies, shops and importers can order our trays and boxes from 25 pieces of a design. Made to order; sizes on request.", "",
         'Design pictures show the look of a piece; wood grain and resin differ a little on every piece. Photos marked "from our workshop" are real photos.', "",
         "## Contact", "",
         f"- WhatsApp: {WA_PRINTED} ({wa(HELLO).split('?')[0]})", f"- Email: {EMAIL}",
         "- How an order starts: send the piece and the number, on WhatsApp or by mail, with your city.", "",
         "## Main pages", "",
         f"- [Home and shop]({SITE}/): trays and boxes, mango wood from our workshop, and resin trays made to order. Ask us about delivery, unless the product page says it is included.",
         f"- [Bulk and hotel orders]({SITE}/bulk.html): bulk orders from 25 pieces, for hotels, gifting companies, shops and importers.",
         *[f"- [{t['h1'].rstrip('.')}]({SITE}/{t['slug']}.html): {t['kind']} made to order, for shops, hotels, gifting companies and importers." for t in TRADE],
         f"- [Made to order designs]({SITE}/designs.html): {ALL_N} more designs. Every picture there is a design picture, made to show the piece; some designs have no picture yet. {DESIGNS_PRICE_LINE}", "",
         "## Pieces", ""]
    L += [f"- [{p['name']}]({SITE}/{p['slug']}.html): {p['short']}; {price(p)}" for p in PRODUCTS]
    L += ["", "## Made to order designs, by kind", ""] + (llms_kinds(pages) if pages else [])
    L += ["", "## Wholesale pages, for trade buyers", ""]
    L += [f"- [{t['h1'].rstrip('.')}]({SITE}/{t['slug']}.html): {t['desc']} No prices on this page; ask for a quote." for t in TRADE]
    L += ["", "## Bulk terms (from the bulk page)", ""] + [f"- {a}: {b}" for a, b in terms]
    return "\n".join(L) + "\n"


RATEBOOK = os.environ.get("WK_RATEBOOK", "/home/user/agency-research/businesses/woodkari/RATEBOOK.csv")
RATE_CODE = {"gold-flake-resin-tray": "RT-04"}  # page key -> rate book code


def price_faults(shown, rates):
    """shown = {code: 25+ price printed on the site}; rates = {code: rate book row}. A number is printed only for a
    settled ('tay') rate (audit F001): it must be that rate exactly and not under cost (D-935 keeps RT-04 650 under
    the x 1.25 floor)."""
    bad = []
    for code, price in sorted(shown.items()):
        r = rates.get(RATE_CODE.get(code, code))
        if not r or r["status"].strip() != "tay" or not r["thok_25"].strip():
            bad.append(f"{code}: site Rs {price}, but the rate book rate is not 'tay'")
        elif price != int(float(r["thok_25"])):
            bad.append(f"{code}: site Rs {price}, rate book Rs {r['thok_25']} (tay)")
        elif r["cost_rs"].strip() and price < float(r["cost_rs"]) - 1:
            bad.append(f"{code}: site Rs {price} is under cost {r['cost_rs']}")
    return bad


def shown_bulk_prices():
    shown = {it["code"]: it["bulk"] for it in OW if it.get("bulk") and it["code"] not in BULK_ONLY_PRICE}
    shown.update(BULK_ONLY_PRICE)
    m = re.search(r"₹([\d,]+) per piece", DIRECT_SALE["OW-36"]["bulk"])
    if m and int(m.group(1).replace(",", "")) != shown.get("OW-36"):
        sys.exit("PRICE CLASH: OW-36 bulk line and OW list differ")
    return shown


def check_prices():
    import csv
    with open(RATEBOOK, newline="", encoding="utf-8") as f:
        rates = {r["code"].strip(): r for r in csv.DictReader(f)}
    bad = price_faults(shown_bulk_prices(), rates)
    bad += [f"{it['code']}: size price printed, but the rate book rate is not 'tay'" for it in BX
            if any(p for _, p in it["sizes"]) and (rates.get(it["code"]) or {}).get("status", "").strip() != "tay"]
    if bad:
        sys.exit("PRICE NOT AS RATE BOOK:\n" + "\n".join(bad))


LOOK_RE = re.compile(r"\b(?:marble|(?:stone|quartz|horn|pearl)[- ]look)\b", re.I)
SUBSTANCE_RE = re.compile(r"\b(marble|stone|quartz|horn|mother-of-pearl)\b(?![- ]look)", re.I)


def material_faults(items):
    """A title that says 'marble' or '... look' may not name that real substance as the material."""
    return [f"{x['code']}: title '{x['name']}', material '{x['material']}'" for x in items
            if LOOK_RE.search(x["name"]) and SUBSTANCE_RE.search(x["material"])]


def check_materials():
    bad = material_faults(LST)
    if bad:
        sys.exit("MATERIAL SAYS A REAL SUBSTANCE FOR A LOOK:\n" + "\n".join(bad))


BEFORE_LOCK_MAX = 382  # rows never checked at full size; this number only goes down (audit F163)


def check_photos(pages):
    """Machine lock (mistakes 65, 70): every picture a page references must have a row in build/photo_pass.csv
    (a full-size Checker pass). Key = file name in img/ without "-600" and without the extension, e.g. m-px-02-a."""
    import csv, re
    with open(os.path.join(ROOT, "build", "photo_pass.csv"), newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["passed_by"].strip()]
    passed = {r["image_file"].strip() for r in rows}
    old = sum(r["passed_by"].startswith("live before lock") for r in rows)
    if old > BEFORE_LOCK_MAX:
        sys.exit(f"PHOTO NOT PASSED: {old} rows say 'live before lock' (limit {BEFORE_LOCK_MAX}). A new picture needs a Checker row.")
    used = set()
    for text in pages.values():
        used.update(m.group(1) for m in re.finditer(r"img/([A-Za-z0-9_.-]+?)(?:-600)?\.(?:webp|jpg|jpeg|png)", text))
    missing = sorted(used - passed)
    if missing:
        sys.exit("PHOTO NOT PASSED: " + ", ".join(missing) + "\nAdd a Checker row to build/photo_pass.csv first (full-size check, see mistakes 65 and 70).")
    files = set()
    for text in pages.values():
        files.update(re.findall(r"img/([A-Za-z0-9_.-]+?\.(?:webp|jpg|jpeg|png))", text))
    changed = changed_pictures(files, rows, os.path.join(ROOT, "img"))
    if changed:
        sys.exit("PHOTO CHANGED AFTER ITS PASS (or no sha1 in photo_pass.csv); file, column, sha1 of today's file:\n" + "\n".join(changed)
                 + "\nCheck the picture at full size again, then write this sha1 in that column of its row.")


def changed_pictures(files, rows, imgdir):
    """files = picture file names the pages show. Returns those that are not the file that was passed
    (photo_pass.csv: sha1 = <key>.webp, sha1_600 = <key>-600.webp, sha1_other = a used .jpg/.png)."""
    import hashlib
    by_key = {r["image_file"].strip(): r for r in rows}
    out = []
    for name in sorted(files):
        stem, ext = name.rsplit(".", 1)
        key = stem[:-4] if stem.endswith("-600") else stem
        col = "sha1_other" if ext != "webp" else "sha1_600" if stem.endswith("-600") else "sha1"
        path = os.path.join(imgdir, name)
        if not os.path.exists(path):
            continue
        with open(path, "rb") as f:
            got = hashlib.sha1(f.read()).hexdigest()
        if got != ((by_key.get(key) or {}).get(col) or "").strip():
            out.append(f"{name} {col} {got}")
    return out


def redirect_page(dst):
    return f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="strict-origin-when-cross-origin"><title>Woodkari</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={dst}"><link rel="canonical" href="{SITE}/{dst}"><script>location.replace("{dst}")</script></head><body><p><a href="{dst}">Continue to Woodkari</a></p></body></html>\n'


def orphan_pages(outdir, pages):
    """audit F438: a design page on disk that this build did not make stays orderable; it becomes a redirect"""
    return sorted(f for f in os.listdir(outdir) if f.startswith("design-") and f.endswith(".html") and f not in pages)


# Ask path on design pages (site-4): quantity chips, optional city box and "Ask by email". Added to the built design pages
# in one place, so the page functions stay as they are. Direct-sale pages with pay links keep their own pack chips.
ASK_NONE_Q, ASK_NONE_C = "not chosen yet", "I will send it"


def ask_block(name, page):
    m = re.search(r'<div class="row"><a class="btn pri wide" href="(https://wa\.me/\d+\?text=[^"]*)">.*?</a></div>', page, re.S)
    if not name.startswith("design-") or not m or 'data-ds="' in page:
        return page
    msg = urllib.parse.unquote(html.unescape(m.group(1)).split("?text=", 1)[1]).rstrip()
    code = re.search(r"design ([A-Za-z0-9-]+)", msg).group(1)
    lines = [x.rstrip() for x in msg.split("\n")]
    lines = [x for x in lines if not x.startswith(("Quantity:", "My city and PIN code:"))]
    lines = [x + " " + ASK_NONE_Q if x.startswith("Size (") and x.endswith(":") else x for x in lines]
    head_txt = "\n".join(lines)
    full = f"{head_txt}\nQuantity: {ASK_NONE_Q}\nMy city and PIN code: {ASK_NONE_C}"
    # "1" only where the page itself shows a one-piece price (D-584, D-609: otherwise we make from a minimum)
    mm = re.search(r"<b>Minimum order</b><span>(\d+) (pieces|sets)", page)
    n, unit = (int(mm.group(1)), mm.group(2)) if mm else (0, "pieces")
    pm = re.search(r'<p class="pr[^"]*"[^>]*>(.*?)</p>', page, re.S)
    price = re.sub(r"<[^>]+>", "", pm.group(1)) if pm else ""
    if "25 sets of one design" in page.split("<h2>More ", 1)[0]:
        unit = "sets"
    furniture = code in {c for gid, c, _, _ in mto_items() if gid in FURNITURE}  # one piece at a time, priced or not (D-1058)
    one = furniture or ("\u20b9" in price and "each, from" not in price)
    qs = [n, n * 2, n * 4] if n else ([1, 25, 50, 100] if one else [25, 50, 100])
    if not one and qs[0] == 25:
        qs = [10] + qs  # D-644
    chips = "".join(f'<button type="button" data-q="{q}" aria-pressed="false">{q}</button>' for q in qs)
    mail = (f"mailto:{EMAIL}?subject=" + urllib.parse.quote(f"Price for design {code}")
            + "&body=" + urllib.parse.quote(full.replace("\n", "\r\n")))
    block = (f'<div class="askbox" data-head="{e(head_txt)}" data-code="{e(code)}">'
             f'<div class="ask-pick"><p class="ask-l">How many {unit}?</p><div class="ask-chips" role="group" aria-label="How many {unit}">{chips}'
             f'<button type="button" data-q="other" aria-pressed="false">Other</button></div>'
             f'<input class="ask-n" type="text" inputmode="numeric" maxlength="7" aria-label="Number of {unit}" placeholder="Number of {unit}" hidden>'
             f'<input class="ask-c" type="text" maxlength="60" autocomplete="off" aria-label="City and PIN code (optional)" placeholder="City and PIN code (optional)"></div>'
             f'<a class="btn line wide ask-mail" href="{e(mail)}">{MAIL}Ask by email</a></div>')
    # the two WhatsApp buttons get the complete message even with no tap (and with no JavaScript)
    old, new = 'href="' + m.group(1) + '"', 'href="' + e(wa(full)) + '"'
    end = m.end()
    page = page[:end] + "\n" + block + page[end:]
    return page.replace(old, new)


ASK_CSS = r"""
.askbox{margin-top:18px}.ask-pick{display:none}.js .ask-pick{display:block}
.ask-l{margin:0 0 8px;font-weight:600}
.ask-chips{display:flex;flex-wrap:wrap;gap:8px}
.ask-chips button{min-width:56px;min-height:44px;padding:8px 14px;border:0;border-radius:var(--r);background:#fff;color:var(--green);box-shadow:inset 0 0 0 1px var(--line);font:600 16px/1.2 var(--sans);cursor:pointer}
.ask-chips button[aria-pressed=true]{background:var(--green);color:#fff;box-shadow:none}
.askbox input{display:block;width:100%;box-sizing:border-box;min-height:48px;margin-top:10px;padding:10px 14px;border:1px solid var(--line);border-radius:var(--r);background:#fff;font:400 16px/1.2 var(--sans);color:inherit}
.askbox input[hidden]{display:none}
.ask-mail{margin-top:12px}
"""

ASK_JS = r"""
(function(){
  var box=document.querySelector('.askbox');if(!box)return;
  var head=box.getAttribute('data-head'),code=box.getAttribute('data-code'),q='';
  var other=box.querySelector('.ask-n'),city=box.querySelector('.ask-c'),mail=box.querySelector('.ask-mail');
  var links=document.querySelectorAll('.buy .row a[href*="wa.me/"], .stick a[href*="wa.me/"]');
  var chips=box.querySelectorAll('[data-q]');
  function put(){
    var m=/^\s*(\d[\d,]*)\s*(pcs?|pieces?|sets?)?\s*$/i.exec(other.value),typed=m?m[1].replace(/,/g,'').replace(/^0+/,''):'';
    var n=q==='other'?typed:q,c=city.value.replace(/\s+/g,' ').trim();
    var text=head+'\nQuantity: '+(n||'__Q__')+'\nMy city and PIN code: '+(c||'__C__');
    var ad='';try{if(sessionStorage.getItem('wkad')==='1')ad='\nI found you on Google.'}catch(x){}
    for(var i=0;i<links.length;i++){links[i].setAttribute('data-picked','1');links[i].setAttribute('href',links[i].getAttribute('href').split('?')[0]+'?text='+encodeURIComponent(text+ad))}
    mail.setAttribute('href',mail.getAttribute('href').split('&body=')[0]+'&body='+encodeURIComponent(text.replace(/\n/g,'\r\n')));
  }
  Array.prototype.forEach.call(chips,function(b){b.addEventListener('click',function(){
    var v=b.getAttribute('data-q');q=q===v?'':v;
    Array.prototype.forEach.call(chips,function(x){x.setAttribute('aria-pressed',x.getAttribute('data-q')===q?'true':'false')});
    other.hidden=q!=='other';if(q==='other')other.focus();
    put();
  })});
  other.addEventListener('input',put);city.addEventListener('input',put);
})();
""".replace("__Q__", ASK_NONE_Q).replace("__C__", ASK_NONE_C)


def main():
    global CARDS, CARD_BY
    if LST_SKIPPED:
        sys.exit("LISTING NOT LIVE: " + "; ".join(LST_SKIPPED) + "\nFix the row, or comment the code out in build/listings_live.txt (its old page then becomes a redirect).")
    CARDS = all_cards()
    CARD_BY = {k: (n, sp, h) for k, n, sp, h in CARDS}
    os.makedirs(OUT, exist_ok=True)
    pages = {}
    w = lambda name, s: pages.__setitem__(name, s)  # buffered: nothing is written until the photo check below passes
    css = CSS.strip() + "\n" + ASK_CSS.strip() + "\n"
    if PREVIEW:
        css = css.replace("url(fonts/", "url(../fonts/")
    import hashlib
    ASSET_V["css"] = hashlib.md5(css.encode("utf-8")).hexdigest()[:8]
    js = JS.strip() + "\n" + ASK_JS.strip() + "\n"
    ASSET_V["js"] = hashlib.md5(js.encode("utf-8")).hexdigest()[:8]
    w("site.css", css)
    w("site.js", js)
    sx = search_data()
    ASSET_V["sx"] = hashlib.md5(sx.encode("utf-8")).hexdigest()[:8]
    w("search.json", sx + "\n")
    w("index.html", page_home())
    w("bulk.html", page_bulk())
    w("404.html", page_404())
    w("terms.html", page_terms())
    for _n, _f in (("privacy.html", page_privacy), ("refund-cancellation.html", page_refund), ("shipping.html", page_shipping), ("contact.html", page_contact), ("about.html", page_about)):
        w(_n, _f())
    w("designs.html", page_designs())
    for name, text in category_pages().items():
        w(name, text)
    for gid, pre, title, line, items in MTO:
        for i in range(MTO_START.get(gid, 1), MTO_START.get(gid, 1) + len(items)):
            if f"{pre}-{i}" in MTO_HOLD: continue
            w(mto_page(f"{pre}-{i}"), page_design(gid, pre, title, line, items, i))
    for it in OW:
        w(mto_page(it["code"]), page_ow(it))
    for it in NB:
        w(mto_page(it["code"]), page_bx(it))
    for it in LST:
        w(mto_page(it["code"]), page_lst(it))
    for p in PRODUCTS:
        w(p["slug"] + ".html", page_product(p))
    TRADE_PAGES_OK.update(pages)
    for t in TRADE:
        w(t["slug"] + ".html", page_trade(t))
    w("wholesale-mdf-boxes.html", page_mdf())
    if not PREVIEW:
        urls = [""] + [p["slug"] + ".html" for p in PRODUCTS] + ["designs.html"] + list(category_pages()) + [mto_page(it["code"]) for it in OW] + [mto_page(it["code"]) for it in NB] + [mto_page(it["code"]) for it in LST] + [mto_page(c) for _, c, _, _ in mto_items()] + ["bulk.html"] + [t["slug"] + ".html" for t in TRADE] + ["wholesale-mdf-boxes.html", "terms.html", "privacy.html", "refund-cancellation.html", "shipping.html", "contact.html", "about.html"]
        w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
        w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
        w("llms.txt", llms_txt(pages))
    for src, dst in (("shop.html", "designs.html"), ("name-and-logo.html", "index.html"), ("fluted-box-tray.html", "trays.html"), ("room-tray.html", "trays.html"), ("design-n100-020.html", "trays.html"), ("design-n100-025.html", "designs.html"), ("design-n100-046.html", "designs.html"), ("design-n100-047.html", "designs.html"), ("design-n100-063.html", "designs.html"), ("design-n100-099.html", "designs.html"), ("design-n100-006.html", "designs.html"), ("design-uz-120.html", "designs.html"), ("design-n100-029.html", "boxes.html"), ("design-uz-150.html", "designs.html"), *((mto_page(c), d) for c, d in HIDE.items())):
        w(src, redirect_page(dst))
    # SEO 13 Dec: BreadcrumbList on every piece page, through its category pages (Google can show this path in place of the bare address)
    slugs = {p["slug"] for p in PRODUCTS}
    for k, nm, sp, _ in CARDS:
        fname = k + ".html" if k in slugs else mto_page(k)
        if not sp or fname not in pages or "BreadcrumbList" in pages[fname]:
            continue
        ld = '<script type="application/ld+json">' + crumb_ld(cat_trail(sp) + [(nm, fname)]) + '</script>\n'
        i = pages[fname].rfind("</body></html>")
        pages[fname] = pages[fname][:i] + ld + pages[fname][i:]
    for name in list(pages):
        pages[name] = ask_block(name, pages[name])
    for name in orphan_pages(OUT, pages):
        print("OLD PAGE -> redirect to designs.html:", name)
        w(name, redirect_page("designs.html"))
    back = [f for c in PIC_OFF for f in glob.glob(os.path.join(ROOT, "img", f"m-{c.lower()}-*"))]
    if back:
        sys.exit("TAKEN-DOWN PICTURE IS IN img/: " + ", ".join(sorted(back)[:10]))
    check_prices()
    check_materials()
    lst_images()  # before the photo check: a new web copy must exist to be compared with its passed sha1
    check_photos(pages)
    __import__("site_claims").stop_if_claims(pages)
    for name, s in pages.items():
        open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)
    print("built", OUT, len(PRODUCTS) + 3 + ALL_N, "pages")


main()
