# CSS Split — Esports Hub

## สรุปการแยกไฟล์

ไฟล์ CSS แยกตามหน้า — **18 ไฟล์** + 1 main.css (ที่ import ทั้งหมด)

| ไฟล์ | ใช้กับหน้า |
|------|----------|
| `base.css` | ทุกหน้า — reset, body, layout, buttons, table, flash, curtain, scroll reveal, footer, admin bar, fe-modal |
| `sidebar.css` | ทุกหน้า — FAB navigation, theme toggle |
| `home.css` | `index.html` — search, quick access, match hero banner, live ticker, stat counters |
| `games.css` | `games.html` + `game_detail.html` — games grid, game cards, LP grid, character popup |
| `teams.css` | `teams.html` — minimal list grid, search, team cards |
| `team-detail.css` | `team_detail.html` — hero, carousel, flip cards, game tabs |
| `players.css` | `player_detail.html` — hero, info cards, bio, achievements, equipment |
| `tournaments.css` | `tournaments.html` + `tournament_detail.html` — list, masthead, match cards, voting |
| `matches.css` | `matches.html` — masthead, filter bar, match rows, status pills |
| `match-detail.css` | `match_detail.html` — hero matchup, voting, info grid |
| `bracket.css` | `bracket.html` — tournament bracket tree |
| `timeline.css` | `timeline.html` — event timeline |
| `profile.css` | `profile.html` — hero, avatar ring, tabs, favorite grids |
| `login.css` | `login.html` — glass card, bg video, login form |
| `admin.css` | `admin.html` — modals, tables, forms, stat cards, dashboard |
| `admin-panel.css` | `admin.html` — fixed sidebar, analytics cards, mobile toggle |
| `responsive.css` | ทุกหน้า — media queries สำหรับ mobile/tablet |
| `main.css` | — รวม @import ทั้งหมด |

## สิ่งที่ทำ

- **แยกตามหน้า** — แต่ละไฟล์มีเฉพาะ CSS ที่หน้านั้นใช้
- **ลบ light theme** — เอา `body.light` ทั้ง **53 blocks** ออกหมด
- **รวม media queries** — responsive อยู่ใน `responsive.css` เดียว
- **ลบ CSS ซ้ำ** — deduplicate rule blocks ที่ประกาศซ้ำ
- **Scope CSS variables** — page-specific vars อยู่ใน parent selector แทน `:root`

## วิธีใช้

### Option A: Import ทั้งหมด (เหมือนเดิม)
```html
<link rel="stylesheet" href="css/main.css">
```

### Option B: Import เฉพาะที่ต้องการ (เร็วกว่า)
```html
<!-- ทุกหน้าต้องมี -->
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/sidebar.css">
<link rel="stylesheet" href="css/responsive.css">

<!-- เพิ่มเฉพาะหน้านั้นๆ -->
<link rel="stylesheet" href="css/home.css">       <!-- index.html -->
<link rel="stylesheet" href="css/games.css">      <!-- games.html, game_detail.html -->
<link rel="stylesheet" href="css/teams.css">      <!-- teams.html -->
<link rel="stylesheet" href="css/team-detail.css"> <!-- team_detail.html -->
<link rel="stylesheet" href="css/players.css">    <!-- player_detail.html -->
<link rel="stylesheet" href="css/tournaments.css"> <!-- tournaments.html, tournament_detail.html -->
<link rel="stylesheet" href="css/matches.css">    <!-- matches.html -->
<link rel="stylesheet" href="css/match-detail.css"> <!-- match_detail.html -->
<link rel="stylesheet" href="css/bracket.css">    <!-- bracket.html -->
<link rel="stylesheet" href="css/timeline.css">   <!-- timeline.html -->
<link rel="stylesheet" href="css/profile.css">    <!-- profile.html -->
<link rel="stylesheet" href="css/login.css">      <!-- login.html -->
<link rel="stylesheet" href="css/admin.css">      <!-- admin.html -->
<link rel="stylesheet" href="css/admin-panel.css"> <!-- admin.html -->
```
