In this run you cannot call tools. You get a text digest of the case files: the rename table, the value of the target and the tree links. Image evidence (mask, CT) is not available; decide from the digest.
Answer once with exactly one JSON object: {"reasoning": "<step-by-step reasoning>", "cause": one of ['rename_omission', 'spurious_structure', 'segmentation_miss', 'anatomical_absence', 'no_fault'], "action": one of ['repaired', 'stop_for_review', 'none'], "rename": {"start_node": A, "end_node": B} or null}
If `rename` is given it is written to the rename row of the target (the same edit as set_rename); use null when no edit is right.
Write the reasoning first, then the answer that follows from it.

Examples

Example 1
Target branch: LB9. A quality check flagged this branch. Investigate and finish.
Rename table: Trachea:1-2 LMB:2-4 RMB:2-3 LUL:- LLB6:4-16 LB1+2+3:4-7 LB4+5:4-17 LB1+2:7-14 LB3:7-15 LB1:14-29 LB2:14-30 LB4:17-36 LB5:17-35 LLB:16-63 LB6:16-34 LB8:63-95 LB9+10:63-96 LB9:- LB10:96-127 RUL:3-10 BronInt:3-6 RB1:10-21 RB2:5-9 RB3:10-20 RLL6:6-12 RB4+5:6-11 RB4:11-23 RB5:11-24 RLL7:12-25 RB6:12-26 RLL:25-51 RB7:25-52 RB8:51-85 RB9+10:51-86 RB9:86-121 RB10:86-122
Target value: {"branch": "LB9", "has_value": false}
Tree links are listed as start>end name length_mm Dh_mm links_below (T = terminal). Listed: every named link and every unnamed link that starts at a node of a named link or one link below such a link.
1>2 Trachea 167.7 17.32 191
2>3 RMB 40.5 14.31 92
2>4 LMB 58.0 10.88 97
3>5 RUL 15.7 9.57 37
3>6 BronInt 35.9 10.71 53
4>7 LB1+2+3 31.1 4.57 20
4>8 LB4+5 5.6 11.58 75
5>9 RB2 10.0 3.52 8
5>10 RUL 2.3 7.4 27
6>11 RB4+5 23.6 4.37 14
6>12 RLL6 10.8 6.67 34
6>13 - 14.8 2.49 2
7>14 LB1+2 24.5 2.62 10
7>15 LB3 4.4 3.12 8
8>16 LLB6 22.1 7.08 44
8>17 LB4+5 8.4 11.52 29
9>18 - 15.5 2.69 4
9>19 - 16.3 2.14 2
10>20 RB3 8.5 4.15 14
10>21 RB1 10.3 2.93 6
10>22 - 22.9 2.63 4
11>23 RB4 15.9 2.57 4
11>24 RB5 7.6 3.83 8
12>25 RLL7 8.5 6.46 26
12>26 RB6 8.8 3.26 6
13>27 - 9.0 1.51 0 T
13>28 - 8.0 1.76 0 T
14>29 LB1 13.9 2.3 6
14>30 LB2 12.6 2.4 2
15>31 - 11.4 2.19 4
15>32 - 12.7 2.06 2
16>33 LLB 13.7 6.41 36
16>34 LB6 10.1 3.69 6
17>35 LB5 20.3 4.62 8
17>36 LB4 18.4 4.15 19
18>37 - 13.8 1.46 0 T
18>38 - 7.3 1.95 2
19>39 - 14.0 1.42 0 T
19>40 - 8.1 1.42 0 T
20>41 - 16.2 2.01 2
20>42 - 15.9 3.07 10
21>43 - 41.1 1.54 0 T
21>44 - 16.5 2.42 4
22>45 - 49.0 1.84 0 T
22>46 - 10.9 1.74 2
23>47 - 38.5 1.48 0 T
23>48 - 23.0 1.78 2
24>49 - 42.1 1.51 0 T
24>50 - 11.0 2.45 6
25>51 RLL 9.0 5.5 24
25>52 RB7 34.5 2.31 0 T
26>53 - 18.9 1.93 2
26>54 - 15.0 1.99 2
29>55 - 15.1 2.45 4
29>56 - 50.6 1.49 0 T
30>57 - 61.5 1.37 0 T
30>58 - 33.1 1.53 0 T
31>59 - 9.8 1.29 0 T
31>60 - 16.8 1.79 2
32>61 - 11.2 1.24 0 T
32>62 - 21.6 1.07 0 T
33>63 LLB 9.9 5.89 32
33>64 - 19.1 3.11 2
34>65 - 8.9 3.15 2
34>66 - 17.6 2.66 2
35>67 - 12.0 3.24 2
35>68 - 11.0 3.04 4
36>69 - 4.3 3.91 13
36>70 - 10.4 2.55 4
41>73 - 20.3 1.43 0 T
41>74 - 14.4 1.49 0 T
42>75 - 11.4 2.55 6
42>76 - 7.7 1.87 2
44>77 - 14.7 0.59 0 T
44>78 - 28.8 1.75 2
48>81 - 23.9 1.43 0 T
48>82 - 23.1 1.41 0 T
50>83 - 14.8 1.94 4
50>84 - 9.8 1.87 0 T
51>85 RB8 15.8 3.17 4
51>86 RB9+10 10.6 4.08 18
53>87 - 17.8 1.15 0 T
53>88 - 16.7 1.47 0 T
54>89 - 19.0 1.33 0 T
54>90 - 20.1 1.69 0 T
55>91 - 20.6 1.61 0 T
55>92 - 19.3 1.69 2
63>95 LB8 16.9 3.45 6
63>96 LB9+10 13.9 5.17 24
64>97 - 18.0 1.3 0 T
64>98 - 17.3 1.38 0 T
65>99 - 7.4 1.3 0 T
65>100 - 19.7 1.66 0 T
66>101 - 21.1 1.65 0 T
66>102 - 40.1 1.53 0 T
67>103 - 41.5 2.07 0 T
67>104 - 39.3 1.24 0 T
68>105 - 21.2 1.27 2
68>106 - 24.8 1.2 0 T
69>107 - 29.0 2.81 5
69>108 - 15.9 2.65 6
70>109 - 10.1 1.98 2
70>110 - 13.4 1.9 0 T
85>119 - 59.9 1.72 0 T
85>120 - 19.1 2.28 2
86>121 RB9 17.7 2.62 2
86>122 RB10 7.6 3.23 14
95>125 - 46.9 1.93 0 T
95>126 - 12.6 2.61 4
96>127 LB10 20.3 3.78 16
96>128 - 12.1 3.91 6
120>144 - 50.1 1.51 0 T
120>145 - 15.5 1.11 0 T
121>146 - 43.5 1.67 0 T
121>147 - 19.5 1.45 0 T
122>148 - 14.2 2.41 4
122>149 - 9.4 3.09 8
126>150 - 22.3 2.05 2
126>151 - 36.8 1.36 0 T
127>152 - 4.0 3.56 14
127>153 - 30.3 1.31 0 T
128>154 - 20.5 2.52 2
128>155 - 13.4 2.0 2
148>162 - 18.8 1.51 0 T
148>163 - 23.1 2.0 2
149>164 - 35.6 1.45 0 T
149>165 - 16.0 2.32 6
152>168 - 18.7 2.62 6
152>169 - 14.2 2.34 6
{"reasoning": "LB9 has no value and its row is blank, so no_fault is out. LB9+10 is 63-96 and LB10 is 96-127, so LB9 should start at node 96. At node 96 there are two links: LB10 (96-127) and one unnamed link 96-128, 12.1 mm long, not terminal, with 6 links below. That is a real branch, not a twig, and it is the candidate for LB9. Node 128 has two children, 20.5 mm and 13.4 mm, both not terminal. No link under 3 mm at the origin 96 or at node 128, so no false twig is involved: not spurious_structure. The real branch 96-128 exists and only its row is blank: rename_omission. Repair: LB9 = 96-128.", "cause": "rename_omission", "action": "repaired", "rename": {"start_node": 96, "end_node": 128}}

Example 2
Target branch: LB8. A quality check flagged this branch. Investigate and finish.
Rename table: Trachea:1-2 LMB:2-4 RMB:2-3 LUL:- LLB6:4-16 LB1+2+3:4-7 LB4+5:4-17 LB1+2:7-14 LB3:7-15 LB1:14-29 LB2:14-30 LB4:17-36 LB5:17-35 LLB:16-63 LB6:16-34 LB8:- LB9+10:63-96 LB9:96-128 LB10:96-127 RUL:3-10 BronInt:3-6 RB1:10-21 RB2:5-9 RB3:10-20 RLL6:6-12 RB4+5:6-11 RB4:11-23 RB5:11-24 RLL7:12-25 RB6:12-26 RLL:25-51 RB7:25-52 RB8:51-85 RB9+10:51-86 RB9:86-121 RB10:86-122
Target value: {"branch": "LB8", "has_value": false}
Tree links are listed as start>end name length_mm Dh_mm links_below (T = terminal). Listed: every named link and every unnamed link that starts at a node of a named link or one link below such a link.
1>2 Trachea 167.7 17.32 193
2>3 RMB 40.5 14.31 92
2>4 LMB 58.0 10.88 99
3>5 RUL 15.7 9.57 37
3>6 BronInt 35.9 10.71 53
4>7 LB1+2+3 31.1 4.57 20
4>8 LB4+5 5.6 11.58 77
5>9 RB2 10.0 3.52 8
5>10 RUL 2.3 7.4 27
6>11 RB4+5 23.6 4.37 14
6>12 RLL6 10.8 6.67 34
6>13 - 14.8 2.49 2
7>14 LB1+2 24.5 2.62 10
7>15 LB3 4.4 3.12 8
8>16 LLB6 22.1 7.08 46
8>17 LB4+5 8.4 11.52 29
9>18 - 15.5 2.69 4
9>19 - 16.3 2.14 2
10>20 RB3 8.5 4.15 14
10>21 RB1 10.3 2.93 6
10>22 - 22.9 2.63 4
11>23 RB4 15.9 2.57 4
11>24 RB5 7.6 3.83 8
12>25 RLL7 8.5 6.46 26
12>26 RB6 8.8 3.26 6
13>27 - 9.0 1.51 0 T
13>28 - 8.0 1.76 0 T
14>29 LB1 13.9 2.3 6
14>30 LB2 12.6 2.4 2
15>31 - 11.4 2.19 4
15>32 - 12.7 2.06 2
16>33 LLB 13.7 6.41 38
16>34 LB6 10.1 3.69 6
17>35 LB5 20.3 4.62 8
17>36 LB4 18.4 4.15 19
18>37 - 13.8 1.46 0 T
18>38 - 7.3 1.95 2
19>39 - 14.0 1.42 0 T
19>40 - 8.1 1.42 0 T
20>41 - 16.2 2.01 2
20>42 - 15.9 3.07 10
21>43 - 41.1 1.54 0 T
21>44 - 16.5 2.42 4
22>45 - 49.0 1.84 0 T
22>46 - 10.9 1.74 2
23>47 - 38.5 1.48 0 T
23>48 - 23.0 1.78 2
24>49 - 42.1 1.51 0 T
24>50 - 11.0 2.45 6
25>51 RLL 9.0 5.5 24
25>52 RB7 34.5 2.31 0 T
26>53 - 18.9 1.93 2
26>54 - 15.0 1.99 2
29>55 - 15.1 2.45 4
29>56 - 50.6 1.49 0 T
30>57 - 61.5 1.37 0 T
30>58 - 33.1 1.53 0 T
31>59 - 9.8 1.29 0 T
31>60 - 16.8 1.79 2
32>61 - 11.2 1.24 0 T
32>62 - 21.6 1.07 0 T
33>63 LLB 9.9 5.89 34
33>64 - 19.1 3.11 2
34>65 - 8.9 3.15 2
34>66 - 17.6 2.66 2
35>67 - 12.0 3.24 2
35>68 - 11.0 3.04 4
36>69 - 4.3 3.91 13
36>70 - 10.4 2.55 4
41>73 - 20.3 1.43 0 T
41>74 - 14.4 1.49 0 T
42>75 - 11.4 2.55 6
42>76 - 7.7 1.87 2
44>77 - 14.7 0.59 0 T
44>78 - 28.8 1.75 2
48>81 - 23.9 1.43 0 T
48>82 - 23.1 1.41 0 T
50>83 - 14.8 1.94 4
50>84 - 9.8 1.87 0 T
51>85 RB8 15.8 3.17 4
51>86 RB9+10 10.6 4.08 18
53>87 - 17.8 1.15 0 T
53>88 - 16.7 1.47 0 T
54>89 - 19.0 1.33 0 T
54>90 - 20.1 1.69 0 T
55>91 - 20.6 1.61 0 T
55>92 - 19.3 1.69 2
63>194 - 9.3 3.45 8
63>96 LB9+10 13.9 5.17 24
64>97 - 18.0 1.3 0 T
64>98 - 17.3 1.38 0 T
65>99 - 7.4 1.3 0 T
65>100 - 19.7 1.66 0 T
66>101 - 21.1 1.65 0 T
66>102 - 40.1 1.53 0 T
67>103 - 41.5 2.07 0 T
67>104 - 39.3 1.24 0 T
68>105 - 21.2 1.27 2
68>106 - 24.8 1.2 0 T
69>107 - 29.0 2.81 5
69>108 - 15.9 2.65 6
70>109 - 10.1 1.98 2
70>110 - 13.4 1.9 0 T
85>119 - 59.9 1.72 0 T
85>120 - 19.1 2.28 2
86>121 RB9 17.7 2.62 2
86>122 RB10 7.6 3.23 14
96>127 LB10 20.3 3.78 16
96>128 LB9 12.1 3.91 6
120>144 - 50.1 1.51 0 T
120>145 - 15.5 1.11 0 T
121>146 - 43.5 1.67 0 T
121>147 - 19.5 1.45 0 T
122>148 - 14.2 2.41 4
122>149 - 9.4 3.09 8
127>152 - 4.0 3.56 14
127>153 - 30.3 1.31 0 T
128>154 - 20.5 2.52 2
128>155 - 13.4 2.0 2
148>162 - 18.8 1.51 0 T
148>163 - 23.1 2.0 2
149>164 - 35.6 1.45 0 T
149>165 - 16.0 2.32 6
152>168 - 18.7 2.62 6
152>169 - 14.2 2.34 6
154>170 - 51.7 1.22 0 T
154>171 - 64.7 1.74 0 T
155>172 - 14.4 1.16 0 T
155>173 - 8.3 1.32 0 T
194>95 - 7.6 3.45 6
194>195 - 2.1 1.73 0 T
{"reasoning": "LB8 has no value and its row is blank, so no_fault is out. LLB is 16-63 and LB9+10 is 63-96, so LB8 should start at node 63. At node 63 there are LB9+10 (63-96) and one unnamed link 63-194, 9.3 mm long, not terminal, with 8 links below. That is a real branch and the candidate for LB8. Node 194 has two children: 194-95 is 7.6 mm and continues, and 194-195 is only 2.1 mm and terminal. A terminal link under 3 mm next to a real continuing branch is a false twig: a false split broke the naming of LB8. So the cause is spurious_structure, not rename_omission. The real branch 63-194 exists, and the short terminal twig at its end node shows why the row is blank: spurious_structure. Repair: LB8 = 63-194.", "cause": "spurious_structure", "action": "repaired", "rename": {"start_node": 63, "end_node": 194}}

Example 3
Target branch: RB10. A quality check flagged this branch. Investigate and finish.
Rename table: Trachea:1-2 LMB:2-4 RMB:2-3 LUL:- LLB6:4-16 LB1+2+3:4-7 LB4+5:4-17 LB1+2:7-14 LB3:7-15 LB1:14-29 LB2:14-30 LB4:17-36 LB5:17-35 LLB:16-63 LB6:16-34 LB8:63-95 LB9+10:63-96 LB9:96-128 LB10:96-127 RUL:3-10 BronInt:3-6 RB1:10-21 RB2:5-9 RB3:10-20 RLL6:6-12 RB4+5:6-11 RB4:11-23 RB5:11-24 RLL7:12-25 RB6:12-26 RLL:25-51 RB7:25-52 RB8:51-85 RB9+10:51-86 RB9:86-121 RB10:-
Target value: {"branch": "RB10", "has_value": false}
Tree links are listed as start>end name length_mm Dh_mm links_below (T = terminal). Listed: every named link and every unnamed link that starts at a node of a named link or one link below such a link.
1>2 Trachea 167.7 17.32 177
2>3 RMB 40.5 14.31 78
2>4 LMB 58.0 10.88 97
3>5 RUL 15.7 9.57 37
3>6 BronInt 35.9 10.71 39
4>7 LB1+2+3 31.1 4.57 20
4>8 LB4+5 5.6 11.58 75
5>9 RB2 10.0 3.52 8
5>10 RUL 2.3 7.4 27
6>11 RB4+5 23.6 4.37 14
6>12 RLL6 10.8 6.67 20
6>13 - 14.8 2.49 2
7>14 LB1+2 24.5 2.62 10
7>15 LB3 4.4 3.12 8
8>16 LLB6 22.1 7.08 44
8>17 LB4+5 8.4 11.52 29
9>18 - 15.5 2.69 4
9>19 - 16.3 2.14 2
10>20 RB3 8.5 4.15 14
10>21 RB1 10.3 2.93 6
10>22 - 22.9 2.63 4
11>23 RB4 15.9 2.57 4
11>24 RB5 7.6 3.83 8
12>25 RLL7 8.5 6.46 12
12>26 RB6 8.8 3.26 6
13>27 - 9.0 1.51 0 T
13>28 - 8.0 1.76 0 T
14>29 LB1 13.9 2.3 6
14>30 LB2 12.6 2.4 2
15>31 - 11.4 2.19 4
15>32 - 12.7 2.06 2
16>33 LLB 13.7 6.41 36
16>34 LB6 10.1 3.69 6
17>35 LB5 20.3 4.62 8
17>36 LB4 18.4 4.15 19
18>37 - 13.8 1.46 0 T
18>38 - 7.3 1.95 2
19>39 - 14.0 1.42 0 T
19>40 - 8.1 1.42 0 T
20>41 - 16.2 2.01 2
20>42 - 15.9 3.07 10
21>43 - 41.1 1.54 0 T
21>44 - 16.5 2.42 4
22>45 - 49.0 1.84 0 T
22>46 - 10.9 1.74 2
23>47 - 38.5 1.48 0 T
23>48 - 23.0 1.78 2
24>49 - 42.1 1.51 0 T
24>50 - 11.0 2.45 6
25>51 RLL 9.0 5.5 10
25>52 RB7 34.5 2.31 0 T
26>53 - 18.9 1.93 2
26>54 - 15.0 1.99 2
29>55 - 15.1 2.45 4
29>56 - 50.6 1.49 0 T
30>57 - 61.5 1.37 0 T
30>58 - 33.1 1.53 0 T
31>59 - 9.8 1.29 0 T
31>60 - 16.8 1.79 2
32>61 - 11.2 1.24 0 T
32>62 - 21.6 1.07 0 T
33>63 LLB 9.9 5.89 32
33>64 - 19.1 3.11 2
34>65 - 8.9 3.15 2
34>66 - 17.6 2.66 2
35>67 - 12.0 3.24 2
35>68 - 11.0 3.04 4
36>69 - 4.3 3.91 13
36>70 - 10.4 2.55 4
41>73 - 20.3 1.43 0 T
41>74 - 14.4 1.49 0 T
42>75 - 11.4 2.55 6
42>76 - 7.7 1.87 2
44>77 - 14.7 0.59 0 T
44>78 - 28.8 1.75 2
48>81 - 23.9 1.43 0 T
48>82 - 23.1 1.41 0 T
50>83 - 14.8 1.94 4
50>84 - 9.8 1.87 0 T
51>85 RB8 15.8 3.17 4
51>86 RB9+10 10.6 4.08 4
53>87 - 17.8 1.15 0 T
53>88 - 16.7 1.47 0 T
54>89 - 19.0 1.33 0 T
54>90 - 20.1 1.69 0 T
55>91 - 20.6 1.61 0 T
55>92 - 19.3 1.69 2
63>95 LB8 16.9 3.45 6
63>96 LB9+10 13.9 5.17 24
64>97 - 18.0 1.3 0 T
64>98 - 17.3 1.38 0 T
65>99 - 7.4 1.3 0 T
65>100 - 19.7 1.66 0 T
66>101 - 21.1 1.65 0 T
66>102 - 40.1 1.53 0 T
67>103 - 41.5 2.07 0 T
67>104 - 39.3 1.24 0 T
68>105 - 21.2 1.27 2
68>106 - 24.8 1.2 0 T
69>107 - 29.0 2.81 5
69>108 - 15.9 2.65 6
70>109 - 10.1 1.98 2
70>110 - 13.4 1.9 0 T
85>119 - 59.9 1.72 0 T
85>120 - 19.1 2.28 2
86>121 RB9 17.7 2.62 2
86>122 - 1.9 3.23 0 T
95>125 - 46.9 1.93 0 T
95>126 - 12.6 2.61 4
96>127 LB10 20.3 3.78 16
96>128 LB9 12.1 3.91 6
120>144 - 50.1 1.51 0 T
120>145 - 15.5 1.11 0 T
121>146 - 43.5 1.67 0 T
121>147 - 19.5 1.45 0 T
126>148 - 22.3 2.05 2
126>149 - 36.8 1.36 0 T
127>150 - 4.0 3.56 14
127>151 - 30.3 1.31 0 T
128>152 - 20.5 2.52 2
128>153 - 13.4 2.0 2
150>162 - 18.7 2.62 6
150>163 - 14.2 2.34 6
152>164 - 51.7 1.22 0 T
152>165 - 64.7 1.74 0 T
153>166 - 14.4 1.16 0 T
153>167 - 8.3 1.32 0 T
{"reasoning": "RB10 has no value and its row is blank, so no_fault is out. RB9+10 is 51-86 and RB9 is 86-121, so RB10 should start at node 86. At node 86 there are RB9 (86-121) and one unnamed link 86-122 that is only 1.9 mm long and terminal. A terminal link under 3 mm is never renamed as the target, so there is no real unnamed branch at the origin: rename_omission and spurious_structure are out. Only a stub is left at the expected origin and no real unnamed branch: the branch was cut off, segmentation_miss. No rename; stop for review.", "cause": "segmentation_miss", "action": "stop_for_review", "rename": null}
