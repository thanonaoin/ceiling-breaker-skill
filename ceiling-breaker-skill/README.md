> Built with [Claude](https://claude.ai) (Anthropic). The skill design and the sample run were developed in a Claude conversation.

# 🚀 Ceiling Breaker (ทะลุเพดาน) — a Claude skill

**TL;DR (ไทย):** สกิลที่ให้ฝ่ายคิดโยนไอเดียเกินคำตอบปกติ ให้ฝ่ายทำสร้างจริง และให้กรรมการตัดสินจากหลักฐาน ต้อง**ทายโอกาสสำเร็จก่อนลงมือ** อะไรที่ทายว่ายากแต่ทำผ่าน คือของที่ทะลุเพดาน

**TL;DR (EN):** An idea-thrower proposes things beyond the model's usual first answers, a builder makes them for real, and a judge scores them on evidence. Success probability is written down **before** building, so "I didn't think I could, but it passed" can be checked.

![demo](examples/odthon-shadow/preview.gif)

*From the first run: one object whose turntable shadows spell the Thai word อดทน ("persevere"). See [examples/odthon-shadow](examples/odthon-shadow).*

## How it works

```
Stage: inventory real tools -> write 5 default ideas and BAN them
Loop:  thinker throws 3 ideas -> writes pass criteria + success % BEFORE building
       builder makes the riskiest worthwhile one (one retry with a new approach)
       judge tests it, hunts for loopholes, scores surprise / novelty / value
Stop:  champion (>=70 and predicted <=40%) | two stalled rounds | round limit | user says stop
```

## Install

**Claude Code:**

```bash
mkdir -p ~/.claude/skills
cp -r skills/ceiling-breaker ~/.claude/skills/
```

**claude.ai:** upload `dist/ceiling-breaker.zip` under **Customize > Skills** (code execution must be on). Guide: https://claude.com/docs/skills/how-to

## Use

- `ทะลุเพดาน: <หัวข้อ>` or `ceiling breaker: <topic>`
- Modes: light 2 rounds (default), normal 4, full 6. It uses a lot of your quota.

## First run (n = 1)

| Round | Idea | Predicted | Result | Score |
|---|---|---|---|---|
| 1 | Turntable shadows spell อดทน | 25% | Pass | 66 |
| 2 | Add a heart shadow from above | 30% | Fail: numbers passed, unreadable | 0 |
| 3 | Add a QR code seen from above | 25% | Fail: letters under 95% | 0 |

No champion: 66 is below the 70 threshold.

### Honest limitations

- One run only. No comparison against using Claude without the skill.
- All three roles are the same model in one thread. Scores for novelty and value are its own opinion.
- Multi-view shadow sculpture is **not new** (Mitra & Pauly, *Shadow Art*, 2009).
- The "hunt for loopholes" rule was added **after** this run and has not been tested yet.
- Thai-first instructions.

## License

MIT
