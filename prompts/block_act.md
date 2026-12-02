Tools
rename_table {}                                  -> every row "name:start_node-end_node" ("name:-" = blank row)
value {"branch": NAME}                           -> whether the branch has a value row, and its Dh
children {"node": N}                             -> links that start at node N: end_node, name ("-" = unnamed), length_mm, Dh_mm, links_below, terminal
parent_link {"node": N}                          -> the link that ends at node N
mask_check {"start_node": A, "end_node": B}      -> whether both nodes lie in the airway mask and are joined inside it (segmented = true), with each node's distance to the mask
ct_check {"node": N}                             -> air-like CT regions (HU < -950) that are outside the mask but touch it within 15 mm of node N
set_rename {"branch": NAME, "start_node": A, "end_node": B} -> writes the rename row of that one branch and recomputes its value
verify {}                                        -> checks every rename row (path exists, no link named twice) and the target value
finish {"cause": one of ['rename_omission', 'spurious_structure', 'segmentation_miss', 'anatomical_absence', 'no_fault'], "action": one of ['repaired', 'stop_for_review', 'none']} -> ends the investigation

Answer every step with exactly one JSON object: {"tool": "<name>", "args": {...}}
Give no explanation and no other keys.

Examples

Example 1
Target branch: LB9. A quality check flagged this branch. Investigate and finish.
{"tool": "rename_table", "args": {}}
RESULT: {"rows": ["Trachea:1-2", "LMB:2-4", "RMB:2-3", "LUL:-", "LLB6:4-16", "LB1+2+3:4-7", "LB4+5:4-17", "LB1+2:7-14", "LB3:7-15", "LB1:14-29", "LB2:14-30", "LB4:17-36", "LB5:17-35", "LLB:16-63", "LB6:16-34", "LB8:63-95", "LB9+10:63-96", "LB9:-", "LB10:96-127", "RUL:3-10", "BronInt:3-6", "RB1:10-21", "RB2:5-9", "RB3:10-20", "RLL6:6-12", "RB4+5:6-11", "RB4:11-23", "RB5:11-24", "RLL7:12-25", "RB6:12-26", "RLL:25-51", "RB7:25-52", "RB8:51-85", "RB9+10:51-86", "RB9:86-121", "RB10:86-122"]}
{"tool": "value", "args": {"branch": "LB9"}}
RESULT: {"branch": "LB9", "has_value": false}
{"tool": "children", "args": {"node": 96}}
RESULT: {"node": 96, "links": [{"start_node": 96, "end_node": 127, "name": "LB10", "length_mm": 20.3, "Dh_mm": 3.78, "links_below": 16, "terminal": false}, {"start_node": 96, "end_node": 128, "name": "-", "length_mm": 12.1, "Dh_mm": 3.91, "links_below": 6, "terminal": false}]}
{"tool": "mask_check", "args": {"start_node": 96, "end_node": 128}}
RESULT: {"start_node": 96, "end_node": 128, "start_node_to_mask_mm": 0.3, "end_node_to_mask_mm": 0.3, "segmented": true, "reading": "both nodes lie in the airway mask and are joined inside it"}
{"tool": "children", "args": {"node": 128}}
RESULT: {"node": 128, "links": [{"start_node": 128, "end_node": 154, "name": "-", "length_mm": 20.5, "Dh_mm": 2.52, "links_below": 2, "terminal": false}, {"start_node": 128, "end_node": 155, "name": "-", "length_mm": 13.4, "Dh_mm": 2.0, "links_below": 2, "terminal": false}]}
{"tool": "ct_check", "args": {"node": 96}}
RESULT: {"node": 96, "unsegmented_airlike_regions": [], "reading": "none found"}
{"tool": "set_rename", "args": {"branch": "LB9", "start_node": 96, "end_node": 128}}
RESULT: {"written": "LB9:96-128", "branch": "LB9", "has_value": true, "Dh_mm": 3.91}
{"tool": "verify", "args": {}}
RESULT: {"issues": ["LB4+5 and LLB6 both use the link 4->8"], "target": {"branch": "LB9", "has_value": true, "Dh_mm": 3.91}}
{"tool": "finish", "args": {"cause": "rename_omission", "action": "repaired"}}
RESULT: {"finished": true}

Example 2
Target branch: LB8. A quality check flagged this branch. Investigate and finish.
{"tool": "rename_table", "args": {}}
RESULT: {"rows": ["Trachea:1-2", "LMB:2-4", "RMB:2-3", "LUL:-", "LLB6:4-16", "LB1+2+3:4-7", "LB4+5:4-17", "LB1+2:7-14", "LB3:7-15", "LB1:14-29", "LB2:14-30", "LB4:17-36", "LB5:17-35", "LLB:16-63", "LB6:16-34", "LB8:-", "LB9+10:63-96", "LB9:96-128", "LB10:96-127", "RUL:3-10", "BronInt:3-6", "RB1:10-21", "RB2:5-9", "RB3:10-20", "RLL6:6-12", "RB4+5:6-11", "RB4:11-23", "RB5:11-24", "RLL7:12-25", "RB6:12-26", "RLL:25-51", "RB7:25-52", "RB8:51-85", "RB9+10:51-86", "RB9:86-121", "RB10:86-122"]}
{"tool": "value", "args": {"branch": "LB8"}}
RESULT: {"branch": "LB8", "has_value": false}
{"tool": "children", "args": {"node": 63}}
RESULT: {"node": 63, "links": [{"start_node": 63, "end_node": 194, "name": "-", "length_mm": 9.3, "Dh_mm": 3.45, "links_below": 8, "terminal": false}, {"start_node": 63, "end_node": 96, "name": "LB9+10", "length_mm": 13.9, "Dh_mm": 5.17, "links_below": 24, "terminal": false}]}
{"tool": "mask_check", "args": {"start_node": 63, "end_node": 194}}
RESULT: {"start_node": 63, "end_node": 194, "start_node_to_mask_mm": 0.4, "end_node_to_mask_mm": 0.5, "segmented": true, "reading": "both nodes lie in the airway mask and are joined inside it"}
{"tool": "children", "args": {"node": 194}}
RESULT: {"node": 194, "links": [{"start_node": 194, "end_node": 95, "name": "-", "length_mm": 7.6, "Dh_mm": 3.45, "links_below": 6, "terminal": false}, {"start_node": 194, "end_node": 195, "name": "-", "length_mm": 2.1, "Dh_mm": 1.73, "links_below": 0, "terminal": true}]}
{"tool": "ct_check", "args": {"node": 63}}
RESULT: {"node": 63, "unsegmented_airlike_regions": [], "reading": "none found"}
{"tool": "set_rename", "args": {"branch": "LB8", "start_node": 63, "end_node": 194}}
RESULT: {"written": "LB8:63-194", "branch": "LB8", "has_value": true, "Dh_mm": 3.45}
{"tool": "verify", "args": {}}
RESULT: {"issues": ["LB4+5 and LLB6 both use the link 4->8"], "target": {"branch": "LB8", "has_value": true, "Dh_mm": 3.45}}
{"tool": "finish", "args": {"cause": "spurious_structure", "action": "repaired"}}
RESULT: {"finished": true}

Example 3
Target branch: RB10. A quality check flagged this branch. Investigate and finish.
{"tool": "rename_table", "args": {}}
RESULT: {"rows": ["Trachea:1-2", "LMB:2-4", "RMB:2-3", "LUL:-", "LLB6:4-16", "LB1+2+3:4-7", "LB4+5:4-17", "LB1+2:7-14", "LB3:7-15", "LB1:14-29", "LB2:14-30", "LB4:17-36", "LB5:17-35", "LLB:16-63", "LB6:16-34", "LB8:63-95", "LB9+10:63-96", "LB9:96-128", "LB10:96-127", "RUL:3-10", "BronInt:3-6", "RB1:10-21", "RB2:5-9", "RB3:10-20", "RLL6:6-12", "RB4+5:6-11", "RB4:11-23", "RB5:11-24", "RLL7:12-25", "RB6:12-26", "RLL:25-51", "RB7:25-52", "RB8:51-85", "RB9+10:51-86", "RB9:86-121", "RB10:-"]}
{"tool": "value", "args": {"branch": "RB10"}}
RESULT: {"branch": "RB10", "has_value": false}
{"tool": "children", "args": {"node": 86}}
RESULT: {"node": 86, "links": [{"start_node": 86, "end_node": 121, "name": "RB9", "length_mm": 17.7, "Dh_mm": 2.62, "links_below": 2, "terminal": false}, {"start_node": 86, "end_node": 122, "name": "-", "length_mm": 1.9, "Dh_mm": 3.23, "links_below": 0, "terminal": true}]}
{"tool": "ct_check", "args": {"node": 86}}
RESULT: {"node": 86, "unsegmented_airlike_regions": [{"volume_mm3": 53.7, "nearest_mm": 3.4, "reach_mm": 14.8, "direction": [-0.05, -0.59, -0.81], "fills_ball": 0.004}], "reading": "air-like lumen continues outside the mask near this node"}
{"tool": "finish", "args": {"cause": "segmentation_miss", "action": "stop_for_review"}}
RESULT: {"finished": true}
