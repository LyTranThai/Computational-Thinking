# Git Commit Log: Week 04 Feature Research & Development

- **Student Name:** Lý Trần Thái  
- **Student ID:** 25125048  
- **Author Email:** `lytranthai1234@gmail.com`  
- **Course:** Computational Thinking (25A01 - CS252)  
- **Feature Repository:** `CS_Comp/Final_Project` (Branch: `Reasearh_on_ASR`)  
- **Lab Repository:** `https://github.com/LyTranThai/Computational-Thinking`  
- **Extraction Command:** `git log --graph --all --stat --since="2026-10-24 00:00:00" --until="2026-11-06 23:59:59"`

---

## 1. Feature Repository Commit Log (`CS_Comp/Final_Project`)

```text
* commit 95a2797a5a052f86813b30a14bb60fb0ffd2627e (HEAD -> Reasearh_on_ASR)
| Author: LyTranThai <lytranthai1234@gmail.com>
| Date:   Fri Nov 6 22:18:40 2026 +0700
| 
|     draft
| 
|  docs/Week04/asr_for_lecture_videos_report.md | 110 +++++++++++++++++++++++++
|  docs/Week04/chart_graph_processing_report.md |  97 ++++++++++++++++++++++
|  docs/Week04/prototype_summary_output.md      |  34 ++++++++
|  docs/Week04/requirement.md                   |   7 ++
|  4 files changed, 248 insertions(+)
| 
* commit 6e99230cc34327f800800cc2eaeb32a7b6b9428e
| Author: FubuGold <trangiahuy211207@gmail.com>
| Date:   Sat Oct 31 18:50:21 2026 +0700
| 
|     chore: extract features from the purposal
| 
|  docs/features-specification.md | 101 +++++++++++++++++++++++++++++++++++++++
|  1 file changed, 101 insertions(+)
| 
* commit 2e740da7a0a9c096930b0a428eca412a65fe23e0
| Author: FubuGold <trangiahuy211207@gmail.com>
| Date:   Sat Oct 31 13:28:58 2026 +0700
| 
|     chore: add the current proposal
| 
|  docs/current-project-proposal.md | 268 +++++++++++++++++++++++++++++++++++++
|  1 file changed, 268 insertions(+)
| 
* commit e5e06d6c2cabc4a26e8b9471f4f9402f56864298
| Author: FubuGold <trangiahuy211207@gmail.com>
| Date:   Tue Oct 27 21:59:40 2026 +0700
| 
|     chore: update template to include 4 pillars of computational thinking
| 
|  adr/README.txt                        | 5 +++++
|  adr/adr_template_by_michael_nygard.md | 2 ++
|  2 files changed, 7 insertions(+)
| 
* commit adb4da1bb3830e0b1d3bf004b7a38b63323af7b0
| Author: FubuGold <trangiahuy211207@gmail.com>
| Date:   Tue Oct 27 20:34:40 2026 +0700
| 
|     chore: add adr template
| 
|  adr/README.txt                        | 12 ++++++++++++
|  adr/adr_template_by_michael_nygard.md | 17 +++++++++++++++++
|  2 files changed, 29 insertions(+)
```

---

## 2. Personal Lab Repository Log (`CS_Comp/Lab`)

```text
* commit 49c42b2be1d964461fa202dc7c311de061c889d0
| Author: LyTranThai <lytranthai1234@gmail.com>
| Date:   Fri Oct 23 18:35:30 2026 +0700
| 
|     Done but can not submit
| 
|  25125048_W02_11/Exercise02/AC.png               | Bin 0 -> 5555 bytes
|  25125048_W02_11/Exercise02/solve.py             |  80 ++++++----------
|  25125048_W02_11/Exercise07/AC.png               | Bin 0 -> 5743 bytes
|  25125048_W02_11/Exercise07/LocalRun.png         | Bin 0 -> 96059 bytes
|  25125048_W02_11/Exercise07/solve.py             | 109 ++++++++++------------
|  25125048_W02_11/Exercise08/AC.png               | Bin 0 -> 5720 bytes
|  25125048_W02_11/Exercise08/LocalRun.png         | Bin 0 -> 82594 bytes
|  25125048_W02_11/Exercise08/input.txt            |   1 +
|  25125048_W02_11/Exercise08/solve.py             |  59 ++++++++++++
|  25125048_W02_11/Exercise09/AC.png               | Bin 0 -> 5446 bytes
|  25125048_W02_11/Exercise09/LocalRun.png         | Bin 0 -> 100881 bytes
|  25125048_W02_11/Exercise09/input.txt            |   3 +
|  25125048_W02_11/Exercise09/solve.py             |  51 ++++++++++
|  25125048_W02_11/Exercise10/AC.png               | Bin 0 -> 6038 bytes
|  25125048_W02_11/Exercise10/LocalRun.png         | Bin 0 -> 110179 bytes
|  25125048_W02_11/Exercise10/input.txt            |   2 +
|  25125048_W02_11/Exercise10/solve.py             |  63 +++++++++++++
|  25125048_W02_11/Exercise11/TeamContribution.md  |   1 +
|  25125048_W02_11/Exercise11/task-distribution.md |  73 +++++++++++++++
|  25125048_W02_11/Git Commit Log.md               |  97 +++++++++++++++++++
|  25125048_W02_11/README.md                       |  54 +++++++++++
|  21 files changed, 482 insertions(+), 111 deletions(-)
| 
* commit 3346e6555b07861e0c5fa0e6f6bf7dd9634d3c69
| Author: LyTranThai <lytranthai1234@gmail.com>
| Date:   Fri Oct 23 18:11:27 2026 +0700
| 
|     Done
| 
|  25125048_W02_11/Exercise01/AC.png              | Bin 0 -> 5890 bytes
|  25125048_W02_11/Exercise01/LocalRun.png        | Bin 0 -> 76122 bytes
|  25125048_W02_11/Exercise01/input.txt           |   1 +
|  25125048_W02_11/Exercise01/solve.py            |  40 +++++++++
|  25125048_W02_11/Exercise02/LocalRun.png        | Bin 0 -> 95591 bytes
|  25125048_W02_11/Exercise02/input.txt           |   4 +
|  25125048_W02_11/Exercise02/solve.py            |  72 +++++++++++++++++
|  25125048_W02_11/Exercise03/AC.png              | Bin 0 -> 14861 bytes
|  25125048_W02_11/Exercise03/LocalRun.png        | Bin 0 -> 95315 bytes
|  25125048_W02_11/Exercise03/input.txt           |   2 +
|  25125048_W02_11/Exercise03/solve.py            |  98 +++++++++++++++++++++++
|  25125048_W02_11/Exercise04/AC.png              | Bin 0 -> 5484 bytes
|  25125048_W02_11/Exercise04/LocalRun.png        | Bin 0 -> 94877 bytes
|  25125048_W02_11/Exercise04/input.txt           |   1 +
|  25125048_W02_11/Exercise04/solve.py            |  43 ++++++++++
|  25125048_W02_11/Exercise05/AC.png              | Bin 0 -> 6127 bytes
|  25125048_W02_11/Exercise05/LocalRun.png        | Bin 0 -> 89119 bytes
|  25125048_W02_11/Exercise05/input.txt           |   7 ++
|  25125048_W02_11/Exercise05/solve.py            |  48 +++++++++++
|  25125048_W02_11/Exercise06/AC.png              | Bin 0 -> 5815 bytes
|  25125048_W02_11/Exercise06/LocalRun.png        | Bin 0 -> 95629 bytes
|  25125048_W02_11/Exercise06/input.txt           |   4 +
|  25125048_W02_11/Exercise06/solve.py            |  58 ++++++++++++++
|  25125048_W02_11/Exercise07/input.txt           |   7 ++
|  25125048_W02_11/Exercise07/solve.py            |  75 +++++++++++++++++
|  25125048_W02_11/Exercise11/TeamContribution.md |   0
|  Requirement/Lab02-Basic Python.md              |  56 +++++++++++++
|  27 files changed, 516 insertions(+)
```
