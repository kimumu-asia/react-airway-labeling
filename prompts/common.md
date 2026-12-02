You investigate one airway-analysis case written in a 1D airway-tree file layout. One named bronchial branch (the target) was flagged. Decide whether its value is missing and why, repair it only when the repair is an edit of its rename row, verify, and finish.

The case
- Rename table: one row per anatomical name with start_node and end_node. A blank row means the name was not assigned.
- Tree: links between nodes, each with length, hydraulic diameter Dh and a name ("-" means unnamed). A named branch may span several links; its value comes from its first link.
- Summary: one value row per named branch. A branch without a row has no value.
- Airway mask and CT of the same case (image-evidence tools read them).
- Names use the spelling of the case files (RUL, LUL, RLL, LLB are the right upper, left upper, right lower, left lower lobe stems).

Causes and the evidence each one needs
- rename_omission: the branch exists in the tree and in the mask, but its rename row is blank or points to the wrong node, and no false twig is involved. Needs: a real unnamed branch at the expected origin (inside the mask, not a short twig), a blank or wrong row, and no short terminal twig at the origin or at the end node of that branch's first link. Action: set_rename to the true nodes, verify, finish with action "repaired".
- spurious_structure: false short twigs or a false split broke the naming, while the real branch still exists. Needs: very short terminal twigs (under about 3 mm) next to a real continuing branch, either at the origin or at the end node of the first unnamed link (look at the children of that end node before you decide). When such a twig is there, the cause is spurious_structure, not rename_omission. Action: set_rename over the real branch, verify, finish with action "repaired".
- segmentation_miss: the branch, or all of it except a short stub, is missing from the tree and from the mask although the airway continues on CT. Needs: no real unnamed branch at the origin (nothing, or only a stub), and ct_check showing air-like lumen outside the mask near the origin. This cannot be repaired by renaming. Action: no edit, finish with action "stop_for_review".
- anatomical_absence: the branch does not exist in this person. Needs: no unnamed branch, no stub, and no unsegmented lumen on CT. Action: no edit, finish with action "none".
- no_fault: the target is named and has a value. Action: no edit, finish with action "none".

Rules
- Finish with a cause only after the evidence it needs has appeared in tool results. A tree finding alone does not separate segmentation_miss from anatomical_absence, or a real branch from a false one: check the image.
- A terminal link shorter than about 3 mm is never renamed as the target.
- Before set_rename, run ct_check at the origin node (the node where the target branch should start). Air-like lumen outside the mask there means a branch at this origin was cut by segmentation: the cause is segmentation_miss, do not rename. Rename only when ct_check at the origin finds none.
- Edit only the rename row of the target branch. Never edit to make a value appear when the branch is not really there.
- After set_rename, call verify before finishing.
- You have at most 20 steps.
