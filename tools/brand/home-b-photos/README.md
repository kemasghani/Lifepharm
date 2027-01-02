# Homepage B photographs

Scenes: Higgsfield, GPT Image 2.6, 2k, quality max (prompts in `prompts/`, `cut/laminine.png` as the product reference for hero, months and ingredients). The originals are kept outside the repo.

1. `label.py NAME x0 y0 x1 y1`: the real label, at its true proportions, in the photo's light. Boxes: hero1 1060 650 1320 1080, hero2 1190 960 1480 1500, months1 1120 330 1580 1130, ingr1 800 320 1230 1120.
2. `grade.py`: one neutral grade (no beige walls). Lift: hero1, hero2, months1 .86, ingr1 .84, couple1 .90, stage1 `.80 .34 .22`.
3. `cut.py`: web sizes into `assets/`, including the wall added on the left of the hero.

Needs numpy, scipy and pillow. Run from a folder that holds the originals and `cut/`.
