# Knot drawings: construction and over/under spec

All eight `handbook/img/kn-*.jpg` are drawn deterministically in code (Python/PIL, 3x supersampled), not generated.
Source code: scratchpad `rah/knots/` (`kr.py` crossing detection, `kr2.py` renderer, one `k_<knot>.py` per knot, `build_knots.py`).

Method: each rope is one ordered centreline (Catmull-Rom through hand-placed waypoints, constant stroke width, flat tan fill).
Every crossing is found by segment intersection. The strand listed as OVER is drawn whole; the UNDER strand has a white gap
(8 px, 6 px for the taut-line) cut on both sides of the over strand. Posts are flat tan cylinders; strands going behind a post are
drawn before the post. Numbers `@n` below are positions along the centreline (low = nearer the first-listed end), so
"order along rope" is the order a human follows with a finger.
Structures follow the public-domain FM 21-76 / Verrill drawings; taut-line and trucker's were derived from the tying
sequence and checked against published photos (structure only).

Canvas sizes are unchanged: bowline 347x881, clove 900x495, eight 900x414, reef 900x364, roundturn 796x785, sheet 386x936,
tautline 900x527, truckers 900x798.

## Bowline (one rope S; standing part enters from the top)
Standing part runs down the left of the "hole", turns into the small ring (the hole), the ring closes over the standing part and the rope
becomes the big loop; its far leg comes back up through the ring and is the end, which goes round behind the standing part and
back down through the ring. Loop is fixed (the end is inside the ring, not a slip).
1. (165,252) standing part OVER end (end passes behind the standing part)
2. (124,361) end OVER standing part (end comes forward again: the "round the tree" wrap)
3. (104,449) ring-closing strand OVER standing part (this makes the small ring)
4. (195,564) ring bottom OVER end (end goes down through the hole, under the ring bottom)
5. (260,539) ring bottom OVER loop leg (loop leg goes up through the hole, under the ring bottom)
6. (213,393) loop leg OVER ring top (leg comes out over the top of the hole)
7. (175,397) end OVER ring top-left (end enters the hole from above)
Check: end enters the hole from above (7), goes up round the standing part (1,2) and back down through the hole (4). Pass.

## Reef (square) knot (rope A ends on the left, rope B ends on the right)
1. (560,120) A's bight tip OVER B's upper arm
2. (343,243) B's bight tip OVER A's lower arm
Two interlocked bights (over then under), both ends of each rope leave on the same side.

## Figure-of-eight (one rope, alternating over/under, 4 crossings, EB1911 shape)
Order along the rope from the left end: under (1), over (2), under (3), over (4), under (4), over (3), under (2), over (1) at positions 32/397, 76/308, 181/530, 253/486.
1. (165,268) @32 over @397  2. (326,157) @308 over @76  3. (704,153) @181 over @530  4. (517,266) @486 over @253
Both ends leave on opposite sides; the right end passes through the right-hand loop and under it.

## Clove hitch (one rope, vertical post, 3 front passes, 2 behind)
Left end -> front pass A (rising) -> behind -> front pass D ("\", second turn) -> behind -> front pass C -> right end.
1. (466,248) D OVER A (second turn crosses over the first)
2. (594,327) D OVER C (end passes under the second turn)
Ends leave left and right at mid-height, under the cross.

## Round turn and two half hitches (post at left, standing part to the right)
Standing part runs right-to-left to the post, goes behind, forward over the front (descending), behind again, forward again (= two full turns), then the end runs right and makes two half hitches round the standing part.
1.(700,370) hitch 2 rising strand OVER standing part  2.(603,370) standing part OVER hitch 2 returning strand
3.(562,370) hitch 1 rising OVER standing part  4.(468,370) standing part OVER hitch 1 returning strand
5.(469,503) hitch 1 returning strand OVER the feeding strand  6.(604,557) hitch 2 returning strand OVER the feeding strand
Each hitch: rise in front of the standing part, over the top, down behind it, cross over its own feeding strand.

## Sheet bend (A thick, makes the bight; B thin)
A: both ends at the top (standing part left, end right), bight at the bottom. B: comes up from the bottom through the bight, round both arms of A at the top, then diagonally down-right with its end tucked under its own standing part.
1.(102,268) A over B  2.(94,472) B over A  3.(135,671) A over B  4.(281,606) B over A  5.(281,463) A over B  6.(232,262) B over A
7.(206,549) B standing diagonal OVER B end (end tucks under itself)
Alternates over/under along both ropes; both free ends leave on the same side (right/top).

## Taut-line hitch (3 step panels side by side, 3 x 560x275 = 1680x275; peg at left)
Drawn with the standard knot-diagram convention: each turn round the standing line is one slanted band IN FRONT of the line (the back part is hidden behind it, shown as a gap in the standing line). Bands are evenly spaced, same angle, same stroke (30 px on a 560 px panel, 5%).
Method (FM 21-76 / Verrill): rope round the peg, end laid across the standing part to make a closed loop; two turns of the end round the standing part inside the loop (towards the peg), one more outside (away from the peg); slide to adjust.
- Panel 1: standing line round the peg; the working end returns above it and crosses OVER the standing line (closing the loop) and stops below it. 1 crossing (end over standing part).
- Panel 2: two bands (C0, C1) lie OVER the standing line R; the tail T leaves the last band. 3 crossings: C0 over R, C1 over R, tail over C1 where it joins.
- Panel 3: three bands (C0, C1, C2) OVER R (the rightmost is the turn outside the loop); a flat double arrow shows the knot slides. 4 crossings.
Markers 1/2/3 are flat discs; no other text.

## Trucker's hitch (3 step panels side by side, 3 x 590x350 = 1770x350; post at left)
Panel 1: slip loop in the standing part = an overhand knot (3 alternating crossings of a trefoil: over, under, over along the rope) whose long lobe is the eye. Panel 2: the end goes round the post (front pass over, back pass behind) and returns right at a separate level, THROUGH the eye: over the eye's left wall, under its right wall. Panel 3: pulled down; the end comes back below the eye, wraps ONE half hitch round the return line (slanted band over the line, tail tucked under its own incoming strand). FM 21-76 finishes the trucker's hitch with TWO half hitches (the volume caption says so); one is drawn for legibility.
The crossing counts below include touching tails near the knot; the true crossings are: trefoil 3 (alternating), return line over left wall / under right wall of the eye (2), half hitch band over return line (1) and tail under incoming strand (1).

### Taut-line panel 1: 1 crossings
 1 (448,160) over=R under=R
### Taut-line panel 2: 3 crossings
 1 (400,159) over=C0 under=R
 2 (328,159) over=C1 under=R
 3 (301,202) over=T under=C1
### Taut-line panel 3: 4 crossings
 1 (472,160) over=C0 under=R
 2 (400,159) over=C1 under=R
 3 (328,159) over=C2 under=R
 4 (301,202) over=T under=C2
### Trucker panel 1: 5 crossings
 1 (367,106) over=R under=R
 2 (316,106) over=R under=R
 3 (292,106) over=R under=R
 4 (274,106) over=R under=R
 5 (329,47) over=R under=R
### Trucker panel 2: 7 crossings
 1 (367,106) over=R under=R
 2 (316,106) over=R under=R
 3 (292,106) over=R under=R
 4 (274,106) over=R under=R
 5 (329,47) over=R under=R
 6 (361,204) over=R under=R
 7 (298,204) over=R under=R
### Trucker panel 3: 10 crossings
 1 (367,106) over=R under=R
 2 (316,106) over=R under=R
 3 (292,106) over=R under=R
 4 (274,106) over=R under=R
 5 (329,47) over=R under=R
 6 (361,204) over=R under=R
 7 (298,204) over=R under=R
 8 (191,204) over=R under=R
 9 (248,204) over=R under=R
 10 (260,294) over=R under=R
