# 📘 FDE Course Notes

Quick-reference notes for my Forward Deployed Engineer (FDE) course — one folder per topic, same 6 sections every time.

## How it's organised
```
fde-course-notes/
├── README.md                 ← you are here (index of all topics)
├── GLOSSARY.md               ← every term, A–Z, one line each
├── topics/
│   ├── _template/            ← copied for every new topic (edit this to add sections)
│   └── NN-topic-name/
│       ├── README.md                    TL;DR + metadata + links
│       ├── 01-concepts.md               topics covered, short & precise
│       ├── 02-code.md                   class code walkthrough
│       ├── code/                        actual code files from class repo
│       ├── 03-tricky-and-important.md   gotchas & must-knows
│       ├── 04-real-world-use.md         banking / e-commerce / other
│       ├── 05-interview-guide.md        expected Q&A
│       └── 06-technical-flow.md         detailed technical flow + diagrams
├── daily-log/                ← one file per class day, links to topics covered
├── cheatsheets/              ← cross-topic one-pagers (e.g. git, SQL, HTTP codes)
├── assets/diagrams/          ← images / exported diagrams
└── scripts/new-topic.sh      ← scaffolds a new topic + daily log + index entry
```

## Daily workflow
```bash
./scripts/new-topic.sh "REST APIs"          # creates topics/NN-rest-apis + daily log + index row
# ...fill in the 6 sections, copy class code into topics/NN-rest-apis/code/
git add -A && git commit -m "Day N: REST APIs" && git push
```

## Adding a new section later
1. Add a file to `topics/_template/` (e.g. `07-hands-on-lab.md`) and link it in `topics/_template/README.md`.
2. New topics get it automatically. For existing topics: `./scripts/new-topic.sh --sync` copies missing section files into every topic.

## Topic index
| # | Topic | Date | Status |
|---|---|---|---|
<!-- TOPIC-INDEX:START -->
<!-- TOPIC-INDEX:END -->
