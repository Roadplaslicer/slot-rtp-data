# Slot RTP database

A slot RTP database lists the return-to-player figure a studio prints for each slot. This repository keeps 36 of those figures in a CSV, each with the URL of the studio page it was taken from and the date it was last compared with that page.

The highest values in the file are Book of 99 at 99% (Relax Gaming’s May 2021 news post) and Mega Joker at 99.00% (NetEnt’s stats block). Jackpot 6000 prints 98.90%, and that page says the RTP potential is up to 98.9%. A higher RTP still leaves a house edge. It is not a way to win.

![Slot RTP database](assets/banner.webp)

The table, the blanks, and the FAQ are on the page [Slot RTP database](docs/slot-rtp-database/index.html).

## Highest RTP slots

| Game | Studio | Printed RTP | House edge (100 − RTP) |
|---|---|---|---|
| Book of 99 | Relax Gaming | 99% | 1.00 |
| Mega Joker | NetEnt | 99.00% | 1.00 |
| Jackpot 6000 | NetEnt | 98.90% (page says up to 98.9%) | 1.10 |
| Blood Suckers | NetEnt | 98.00% | 2.00 |

House edge is arithmetic on the printed figure, not a second number from the studio. Mega Joker’s page describes a basic mode and a Supermeter and does not split the 99.00% by mode. This file does not invent the missing split.

## The CSV

`data/slots-rtp.csv` has game, provider, rtp_percent, hit_frequency_percent, max_payout, volatility, source_url, retrieved, and notes. Hit frequency, max payout and volatility are filled only when the provider page shows them. NetEnt rates volatility on every game page; Pragmatic Play and Relax Gaming pages in this file do not.

From this folder:

```bash
python3 scripts/rank_rtp.py
```

The script sorts by the printed RTP and refuses a row without an https source. It does not download the studio pages again.

The compilation is ours, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit this repository and the studio URL on the row. The pages themselves stay with NetEnt, Pragmatic Play, and Relax Gaming.

## What the file will not tell you

A casino can load another certified RTP for the same title. The in-game rules are the figure that applies there. Gates of Olympus is 96.50% on the Pragmatic Play page in this file; Sugar Rush is 96.50% and Sugar Rush 1000 is 96.00% on their own pages. Video poker is not included. A short sample of spins is not an RTP.

## Gates of Olympus RTP

Gates of Olympus slot RTP is 96.50% on the Pragmatic Play game page, and the launch announcement calls the game highly volatile. Pragmatic Play does not state a max win for the original. Gates of Olympus 1000 has the same 96.50% and a 15,000x max win, Gates of Olympus 2500 is listed at 96.51% on the game page and 96.52% on the launch page with a 25,000x max win, and Super Scatter has a 50,000x max win and no published RTP.

## Sweet Bonanza RTP

[Sweet Bonanza slot RTP, max win and volatility](docs/sweet-bonanza-rtp/index.html): 96.48%, the 21,175x max win, the four versions of the series and a session simulator.

## Starburst RTP

[Starburst slot RTP, max win and volatility](docs/starburst-rtp/index.html): 96.08%, low volatility, a 23% hit frequency and the 800x cap.

## Book of Dead RTP

[Book of Dead slot RTP, max win and volatility](docs/book-of-dead-rtp/index.html): 96.21% from the game rules, the 5,000x max win and the expanding symbol.

## Wolf Gold RTP

[Wolf Gold slot RTP, max win and volatility](docs/wolf-gold-rtp/index.html): 96.01%, the Money Respin and the three fixed jackpots.

## Reactoonz RTP

[Reactoonz slot RTP, max win and volatility](docs/reactoonz-rtp/index.html): 96.51% from the game rules and the cluster paytable.

## Moon Princess RTP

[Moon Princess slot RTP, max win and volatility](docs/moon-princess-rtp/index.html): 96.50% from the game rules, the x20 multiplier and the 100x grid prize.

## Legacy of Dead RTP

[Legacy of Dead slot RTP, max win and volatility](docs/legacy-of-dead-rtp/index.html): 96.58%, the 5,000x max win and how it compares with Book of Dead.

## Mega Moolah RTP

[Mega Moolah slot RTP: base game vs jackpot share](docs/mega-moolah-rtp/index.html): the two-part RTP, the Mega seed and a session cost calculator.

## Buffalo King Megaways RTP

[Buffalo King Megaways slot: RTP, ways and volatility](docs/buffalo-king-megaways-rtp/index.html): 96.52% from Pragmatic Play, the 200,704 ways and a ways calculator.

## Megaways slots

[Megaways slots explained](docs/megaways/index.html): how up to 117,649 ways are counted, an exact model of how often big counts land and a calculator.

## 5 Lions Megaways RTP

[5 Lions Megaways: official RTP, volatility and max win](docs/5-lions-megaways-rtp/index.html): 96.50% from Pragmatic Play and seven free spin modes.

## Great Rhino Megaways RTP

[Great Rhino Megaways: official RTP, max win and bonus](docs/great-rhino-megaways-rtp/index.html): 96.50%, a 20,000x max win and the free spins menu.

## Madame Destiny Megaways RTP

[Madame Destiny Megaways: official RTP and the bonus wheel](docs/madame-destiny-megaways-rtp/index.html): 96.56% from Pragmatic Play and how the wheel shapes the bonus.

## Pirots RTP

[Pirots: official RTP, volatility and max win](docs/pirots-rtp/index.html): ELK Studios data for Pirots, Pirots 2 and Pirots 3 and a session calculator.

## Bonus buy slots

[Bonus buy slots: price, RTP and variance](docs/bonus-buy-slots/index.html): how the buy price ties to RTP, a simulator of bonus buys and the UK and Ontario rules.

## Progressive jackpot slots

[Progressive jackpot slots](docs/progressive-jackpot-slots/index.html): how a jackpot splits the RTP, the break-even jackpot and a calculator.

## Best Megaways slots

[Best Megaways slots by official RTP](docs/best-megaways-slots/index.html): 11 Megaways games compared on studio RTP, ways, max win and volatility.

## Bonanza Megaways RTP

[Bonanza slot RTP: Megaways max win and volatility](docs/bonanza-megaways-rtp/index.html): 96.00%, the 26,000x max win and the reactions in free spins.

## Big Bass Bonanza Megaways RTP

[Big Bass Bonanza Megaways: RTP, max win and the fisherman bonus](docs/big-bass-bonanza-megaways-rtp/index.html): 96.70% from Pragmatic Play and the 4,000x money fish.

## The Dog House Megaways RTP

[The Dog House Megaways: official RTP, max win and the two bonus modes](docs/dog-house-megaways-rtp/index.html): 96.55%, 12,305x and Sticky or Raining Wilds.

## The Dog House RTP

[The Dog House slot RTP, max win and volatility](docs/dog-house-rtp/index.html): 96.51%, the 6,750x max win and the sticky multiplier wilds.

## Big Bass Bonanza RTP

[Big Bass Bonanza slot RTP, max win and volatility](docs/big-bass-bonanza-rtp/index.html): 96.71%, the 2,100x cap and the fisherman bonus ladder.

## Sugar Rush RTP

[Sugar Rush slot demo, RTP and max win](docs/sugar-rush-rtp/index.html): 96.50%, cluster pays on a 7x7 grid and a multiplier calculator.

## Wanted Dead or a Wild RTP

[Wanted Dead or a Wild slot demo, RTP and max win](docs/wanted-dead-or-a-wild-rtp/index.html): four RTP versions from Hacksaw Gaming and a session cost calculator.

Version table, session cost calculator and sources: [Gates of Olympus slot RTP](docs/gates-of-olympus-rtp/index.html).

## What is RTP in slots

RTP in slots is the share of stakes the math is built to pay back over a very long run. It is not what 100 spins return. House edge on a printed figure is 100 minus that figure. A stake pattern does not move the percentage, and the expectation stays a loss while the figure is under 100%.

## How to find the RTP on a slot machine

[How to find the RTP on a slot machine](docs/find-slot-rtp/index.html): where six studios put the RTP in the game rules and what several RTP versions mean.

## Live RTP slot trackers

[Live RTP slot trackers: what the numbers mean](docs/live-rtp-myth/index.html): simulated tracker readings for three 96% slots and a checker for any reading.

`scripts/rtp_100_spins.py` is a toy, not a commercial slot: a 1-in-5 hit pays 4.8 credits, theoretical RTP 96.00%. With seed 20261207, 997 of 10,000 sessions of 100 spins printed that 96.00%. Session 0 printed 110.40%.

The formula, the seeded runs and the spin simulator are on [What is RTP in slot games](docs/what-is-rtp/index.html).

## Slot volatility

Slot volatility is the spread of results around the long-run RTP, most commonly a standard deviation. It is not the hit frequency, and it is not a higher RTP. Three toys on the page are all built at 96.00%, so the house edge is 4.00 points on each. The low toy pays 2 credits on 48% of spins. The high toy pays 24 credits on 4% of spins. The dense toy hits on 84% of spins, and 80% of spins pay less than the stake.

## High volatility slot games

[High volatility slot games](docs/high-volatility-slots/index.html): studio volatility ratings with RTP and max win, and a $100 session simulator.

## Low volatility slots

[Low volatility slots](docs/low-volatility-slots/index.html): studio ratings, RTP, max win and how long a budget lasts.

## Slot RTP calculator

[Slot RTP calculator](docs/slot-rtp-calculator/index.html): expected loss per session, RTP versions and a volatility range for any bet.

## Slot machine odds calculator

[Slot machine odds calculator](docs/slot-machine-odds-calculator/index.html): combinations, hit frequency, RTP and jackpot odds from reel strips.

## Penny slots

Penny slots take one cent per line, but the cheapest spin on NetEnt's Starburst is €0.10 and on Blood Suckers €0.25. Nevada's 1-cent machines kept 8.77% of the money played over the 12 months to September 2026, against 6.23% on $1 machines. Minimum spins, the denomination table and the cost calculator are on [Penny slots: real cost per spin and RTP](docs/penny-slots/index.html).

## Slot machines demo

[Slot machines demo](docs/slot-demo/index.html): demo credits, demo vs real-money RTP and a free demo slot with 1,000 credits.

With 10,000 sessions of 100 spins, more sessions finished down than up on every toy. The medians were 96.00%, 96.00%, and 95.20%, each of them a loss. NetEnt game pages rate volatility as an image: Starburst and Blood Suckers are Medium, Dead or Alive and Starburst XXXtreme are High.

The tables, the seeds and the session simulator are on [Slot volatility explained](docs/slot-volatility/index.html).

## Kelly criterion calculator

A Kelly criterion calculator sizes one win-or-lose bet. The fraction of the bankroll is (b·p − q) / b, where b is the net odds, p is the win probability and q = 1 − p. The page takes decimal, American or fractional odds, shows full, half and quarter Kelly in dollars, and returns a stake of 0 whenever the edge is not positive. Changing the stake does not move a slot's RTP.

## Expected value in gambling

[Expected value in gambling: formula, calculator and examples](docs/expected-value-gambling/index.html): EV for any bet, variance and why staking systems don't change EV.

On a typed 55% at even money the full fraction is 1/10. On a defined wheel with 37 pockets and 18 winners at even money, the edge is −1/37 and the stake is 0. The form and both tables are on [Kelly criterion calculator](docs/kelly-criterion-calculator/index.html).

From this folder:

```bash
python3 scripts/kelly_examples.py
```

The script checks the fractions. It does not download odds and it does not place a bet.

## Blackjack chart

Basic strategy charts for 1, 2 and 4 to 8 decks with switches for S17/H17, double after split and late surrender. `scripts/blackjack_chart.py` computes stand, hit, double, surrender and split values for every two-card hand from a finite shoe and builds the charts. Page: [Blackjack chart](docs/blackjack-chart/index.html).

## Blackjack bet spread

[Blackjack bet spread calculator and risk of ruin](docs/blackjack-bet-spread/index.html): Hi-Lo ramps from flat to 1-16 with edge, EV, SD and risk of ruin.

## Blackjack payout calculator

[Blackjack payout calculator](docs/blackjack-payout-calculator/index.html): payouts for every hand and what 6:5 costs per hand and per hour.

## Blackjack decks and house edge

[Double deck blackjack house edge vs 6 and 8 decks](docs/blackjack-decks-house-edge/index.html): the house edge for 1 to 8 decks under the same rules, with the Python code.

```
python3 scripts/blackjack_chart.py 6 S17
```

## Blackjack rules

[Blackjack rules](docs/blackjack-rules/index.html): how a round works, every player decision, and what 6:5, H17, no DAS and the number of decks cost in house edge.

## Blackjack simulator

[Blackjack simulator](docs/blackjack-simulator/index.html): a free trainer with strategy hints and a mistake count, and a simulator that deals millions of rounds under your table rules.

## Blackjack odds

[Blackjack odds: win, lose and push probabilities](docs/blackjack-odds/index.html): 43.35% wins, 8.77% pushes and 47.88% losses per round on a 6-deck S17 game, with odds by dealer upcard and starting hand.

## Blackjack calculator

[Blackjack calculator](docs/blackjack-calculator/index.html): best move and EV of every play for your hand, the dealer upcard and your rules.

## Free Bet Blackjack

[Free Bet Blackjack: rules and true house edge](docs/free-bet-blackjack/index.html): free doubles on hard 9 to 11, free splits, the push on a dealer 22, and a house edge of 1.01% on the standard 6-deck H17 table, checked by exact calculation and simulation.

## Blackjack side bets

[Blackjack side bet odds and house edge](docs/blackjack-side-bets/index.html): exact house edge of 21+3, Perfect Pairs, Lucky Ladies, Royal Match, Match the Dealer and insurance for 6 and 8 decks, with the Python code and a paytable calculator.

## How to play craps

[How to play craps](docs/how-to-play-craps/index.html): table diagram, come-out roll and point, every bet, and the exact house edge of each one including free odds.

## Craps house edge

[Craps house edge chart](docs/craps-house-edge/index.html): every bet per bet and per roll, with free odds from 1x to 100x.

## Sic bo house edge

[Sic bo house edge](docs/sic-bo-house-edge/index.html): every bet over all 216 dice outcomes, two pay tables and a calculator.

## Odds calculator

Payout, profit and implied probability for decimal, fractional and American odds, plus the overround, the hold and the no-margin price of a two- or three-way line, with every formula shown. Page: [Odds calculator](docs/odds-calculator/index.html).

## Free roulette simulator

[Free roulette simulator](docs/free-roulette-simulator/index.html): spin a European, French or American wheel with play chips and compare your actual result with the house edge.

## Roulette odds

[Roulette odds for every bet](docs/roulette-odds/index.html): chance of winning, true odds against the payout and the proof that each bet on a single-zero wheel keeps 2.70%.

## Roulette odds chart

[Roulette odds chart](docs/roulette-odds-chart/index.html): every bet on the European and American wheel in one printable table, with payouts, chances, true odds, house edge and a CSV download.

## American roulette odds

[00 roulette odds](docs/american-roulette-odds/index.html): every bet on the double-zero wheel and the 7.89% basket.

## Lightning Roulette odds

[Lightning Roulette odds and official RTP](docs/lightning-roulette-odds/index.html): the 97.10% and 97.30% RTP and how the multipliers make up for the 29:1 straight-up pay, with a calculator.

## Roulette streak odds

[Odds of losing roulette 5 times in a row](docs/roulette-streak-odds/index.html): exact streak odds for any bet on both wheels, with a calculator.

## Martingale roulette

[Martingale roulette odds](docs/martingale-roulette/index.html): cycle odds under a table limit, the expected loss per session and a simulator.

## Green roulette odds

[Green roulette odds: betting on zero](docs/roulette-zero-odds/index.html): zero on single, double and triple zero wheels, la partage and en prison.

## Blackjack basic strategy

Why basic strategy plays each hand the way it does, with exact expected values for the key decisions, and a browser simulator that deals the same game to basic strategy, basic strategy without doubles or splits, never bust and mimic the dealer. Page: [Blackjack basic strategy](docs/blackjack-basic-strategy/index.html).

## Poker rules

Texas Hold'em rules with a diagram of the betting rounds, hand rankings, kickers, split pots and side pots. A short C program counts the best hand in all 2,598,960 five-card and 133,784,560 seven-card sets. Page: [Poker rules](docs/poker-rules/index.html).

## Poker odds calculator

[Poker odds calculator](docs/poker-odds-calculator/index.html): exact Texas Hold'em equity for 2 to 6 hands, with dead cards and open JS code.

## Implied odds calculator

[Implied odds calculator](docs/implied-odds-calculator/index.html): pot odds and implied odds for Hold'em draws and the break-even future winnings.

## Omaha odds calculator

[Omaha odds calculator](docs/omaha-odds-calculator/index.html): exact PLO and PLO5 equity in the browser, with Monte Carlo for random hands.

## Poker ICM calculator

[Poker ICM calculator for tournament payouts](docs/icm-calculator/index.html): Malmuth-Harville equity, finishing chances and the bubble factor in the browser.

## Casino poker house edge

[Ultimate Texas Hold'em house edge vs other casino poker games](docs/casino-poker-house-edge/index.html): house edge per base bet and element of risk, with our own counts for Three Card Poker and Let It Ride.

## Casino games by house edge

[What casino game has the lowest house edge?](docs/casino-games-house-edge/index.html): 36 bets across 14 games ranked by house edge, with the cost per hour.

## House edge

[House edge](docs/house-edge/index.html): the formula worked for roulette and the craps field, house edge vs hold, and a calculator.

## Baccarat game

[Baccarat game](docs/baccarat-game/index.html): free baccarat game, card values, the full third-card table, and exact 8-deck odds and house edge counted by script.

## Baccarat house edge

[Baccarat house edge](docs/baccarat-house-edge/index.html): Banker, Player, Tie, Super 6, EZ Baccarat and side bets by deck count.

## Blackjack Tabelle

A blackjack chart for hard hands, soft hands, and pairs. On a German page, the same chart is what searches call a blackjack sheet. The cells are written by `scripts/blackjack_tabelle.py` for an infinite deck. Switches are dealer stands or hits on soft 17, double after split on or off, and late surrender on or off. The script checks those cells against the Wizard of Odds 4-to-8-deck list and expects exactly two soft-double differences. It does not download that page.

## Blackjack Regeln und Double Down

[Blackjack Regeln](docs/de/blackjack-regeln/index.html) und [Blackjack Double Down](docs/de/blackjack-double-down/index.html): Ablauf einer Runde und wann sich Verdoppeln lohnt.

The 8-deck house edge on the page is Wizard of Odds’ figure for stand on soft 17 with double after split, an expected return of −0.004304 per unit bet. The script does not produce that figure. Basic strategy does not turn the edge positive.

The tables, the two differing cells, and the sources are on [Blackjack Tabelle](docs/de/blackjack-tabelle/index.html).

From this folder:

```bash
python3 scripts/blackjack_tabelle.py
```

## Ruletka online

Ruletka online on the Polish page is a wheel simulator with no deposit and no payout. A standard bet loses 1/37 of the stake in expectation on the 37-pocket wheel and 1/19 on the 38-pocket wheel. The five-number bet 0, 00, 1, 2, 3 pays 6 to 1 and loses 3/38. La partage on an even-money bet loses 1/74. The payout shape is the one on the English Wikipedia page Roulette as read on 7 December 2026: 36/k − 1 to 1, except that five-number bet.

With seed 20261207, 10,000 even-money bets of 1 on red finished at −284 on the single-zero wheel (4,858 red, 4,869 black, 273 zero). The same length on the double-zero wheel finished at −622. A 37-spin slice of the same seed finished at +1, against an expectation of −1. Doubling after a loss, capped at 32, does not change the 1/37. Over 2,000 paths of 100 spins the flat rule staked 100 every time and averaged −2879/1000. The capped doubling rule averaged −16861/2000 and stopped early on 672 paths.

The table, the seed, and the browser wheel are on [Ruletka online](docs/pl/ruletka-symulator/index.html).

From this folder:

```bash
python3 scripts/ruletka_symulator.py
```

## Blackjack

Blackjack on the French page is the round, the two-card natural, and the house edge. A natural is 32/663 from one deck and 192/4043 from six decks. With eight decks, the dealer standing on soft 17, resplits to four hands except aces, and double after split allowed, Wizard of Odds prints an expected return of −0.004304 per unit. Basic strategy does not make that return positive. A 6 to 5 blackjack changes the payout of one natural from 15 to 12 on a stake of 10, and the rule-variation table prices the long-run effect at −1.39 points of player return.

The fractions, the rule effects, and the links to the French chart and simulator are on [Blackjack](docs/fr/blackjack/index.html).

From this folder:

```bash
python3 scripts/blackjack_naturel.py
```

The script prints the two-card fractions, the insurance expectation, and the infinite-shoe chance of busting a hard 12 to 16. It does not download Wizard of Odds, and it does not produce the −0.004304 figure.

## Blackjack in Italian

The Italian hub states the house edge as the sign flip of the eight-deck return: 0.4304% of stake when double after split is allowed, and −0.005721 per unit when it is not. A natural is 32/663 from one deck and 256/5395 from eight decks. Insurance in an infinite shoe is −1/13 of the side stake. A 1 to 1 blackjack, priced on the rule-variation table, removes 2.27 points of player return. The page links the Italian rules, the printable chart, and the hand simulator. A larger stake after a loss does not flip the sign.

The fractions and the links are on [Blackjack](docs/it/blackjack/index.html). The same `scripts/blackjack_naturel.py` reprints the two-card fractions. It still does not produce the −0.004304 figure.

## Blackjack en español

The Spanish hub answers what blackjack is, including the search name 21 blackjack. Under eight decks, dealer stands on soft 17, resplit to four hands except aces, no drawing to split aces, and double after split, the published return is −0.004304 per unit, so the casino edge is 0.4304% of stake. A natural is 32/663 from one deck and 256/5395 from eight decks. Insurance in an infinite shoe is −1/13 of the side stake. Paying a natural 6 to 5 instead of 3 to 2 removes 1.39 points of player return. Basic strategy does not flip the sign.

## Cómo se juega el blackjack

[Cómo se juega el blackjack](docs/es/como-se-juega-blackjack/index.html): reglas paso a paso y una mesa de práctica.

## Tabla blackjack

[Tabla blackjack](docs/es/tabla-blackjack/index.html): estrategia básica según las reglas de la mesa, para 1, 2 o de 4 a 8 barajas, lista para imprimir.

## Valor de las cartas

[Blackjack valor de las cartas](docs/es/valor-cartas-blackjack/index.html): cuánto vale cada carta, manos blandas y duras y probabilidades de las sumas iniciales.

## Simulador de blackjack

[Simulador de blackjack](docs/es/simulador-blackjack/index.html): entrenador gratis y simulación de millones de manos comparada con la ventaja teórica.

## Contar cartas en blackjack

[Contar cartas en blackjack](docs/es/contar-cartas-blackjack/index.html): Hi-Lo, conteo real, simulador para practicar y la ventaja real con su varianza.

## Calculadora de blackjack

[Calculadora de blackjack](docs/es/calculadora-blackjack/index.html): valor esperado de cada jugada según tus cartas, la del crupier y las reglas de la mesa.

The fractions, the rule effects, and the links to the Spanish chart and simulator are on [Blackjack](docs/es/blackjack/index.html). The same script reprints the fractions. It still does not produce the −0.004304 figure.

## Tragamonedas

[Tragamonedas](docs/es/tragamonedas/index.html): RNG, tabla de pagos y demo de cinco rodillos con el mismo RTP de 95% en volatilidad baja y alta.

## Escalera real póker

[Escalera real póker](docs/es/escalera-real-poker/index.html): probabilidad exacta de la escalera real con 5 cartas (1 en 649,740), en Texas Hold'em (1 en 30,940) y en video póker 9/6 (1 en 40,391).

## Simulador de póker

[Simulador de póker](docs/es/simulador-poker/index.html): equity de Texas Hold'em con tus cartas y hasta 5 rivales, con margen de error.

## Ruleta casino

[Ruleta casino](docs/es/ruleta-casino/index.html): reglas, pagos de cada apuesta, ventaja de la casa de 2.70% y 5.26% y calculadora de sesión.

## Ruleta americana

[Ruleta americana](docs/es/ruleta-americana/index.html): doble cero y ventaja de 2/38 = 5.26%, con la apuesta de cinco números al 7.89%.

## Ruleta europea

[Ruleta europea](docs/es/ruleta-europea/index.html): un solo cero y ventaja de 1/37 = 2.70%, sectores del cilindro y la partage al 1.35%.

## Simulador de ruleta

[Simulador de ruleta](docs/es/simulador-ruleta/index.html): ruleta europea, francesa o americana gratis, series de giros y estadística contra el 2.70% y el 5.26% teóricos.

## Roleta cassino

[Roleta cassino](docs/pt/roleta-cassino/index.html): regras, pagamentos, vantagem da casa de 2,70%, 5,26% e 1,35% e calculadora de sessão.

## Como jogar blackjack

[Como jogar blackjack](docs/pt/como-jogar-blackjack/index.html): a rodada passo a passo e quanto cada regra da mesa custa em vantagem da casa, com calculadora.

## Tabela blackjack

[Tabela blackjack](docs/pt/tabela-blackjack/index.html): estratégia básica para cada mão, com seletor de regras, custo dos erros mais comuns e vantagem da casa.

## O que é caça-níquel

[O que é caça-níquel](docs/pt/o-que-e-caca-niquel/index.html): RNG, tabela de prêmios, RTP, volatilidade, demo grátis e a situação legal no Brasil.

## Blackjack po polsku

The Polish hub is the section map for blackjack. A natural is 32/663 from one deck and 192/4043 from six decks. Hard 16 busts with 8/13 in an infinite shoe, because the ace counts as 1. With eight decks, the dealer standing on soft 17, resplits to four hands except aces, and double after split, Wizard of Odds prints −0.004304 per unit, so the house edge is 0.4304% of stake. Insurance in an infinite shoe is −1/13 of the side stake. A 6 to 5 payout removes 1.39 points of player return. Basic strategy does not flip the sign.

## Symulator blackjacka

[Symulator blackjacka](docs/pl/symulator-blackjack/index.html): darmowy trener z podpowiedzią strategii i symulacja milionów rund.

## Strategia blackjack

[Strategia blackjack](docs/pl/strategia-blackjack/index.html): tabela strategii podstawowej dla 24 zestawów zasad i jej realny efekt.

## Kalkulator blackjacka i liczenie kart

[Kalkulator blackjacka](docs/pl/kalkulator-blackjack/index.html): wartość oczekiwana każdego ruchu. [Liczenie kart](docs/pl/liczenie-kart-blackjack/index.html): Hi-Lo z trenerem i symulacją.

The fractions, the rule effects, and the links to the Polish rules, chart, calculator, and simulator are on [Blackjack](docs/pl/blackjack/index.html). The same script reprints the fractions.

## Tableau blackjack

A French printable chart for European blackjack with no hole card. The dealer takes the second card after the player acts, and a dealer blackjack takes doubles and splits as well as the original stake. The printed grid is the 4-to-8-deck chart: stand on soft 17, double any two cards, double after split, aces may be resplit. UK-21.org prices that six-deck game at 0.55% house edge. Hard 11 against a 10 is a hit, 8s against a 10 or an ace are hits, and aces against an ace are a hit.

`scripts/tableau_blackjack.py` recomputes an infinite shoe. It matches that grid except two soft doubles: ace-2 against a 5, and ace-4 against a 4, which the infinite shoe hits and the 4-to-8-deck grid doubles. If doubling is allowed only on hard 9, 10 and 11, the soft doubles fall back to hit or stand. Michael Shackleford’s house edge for that six-deck restriction is 0.62%.

The grids and the print button are on [Tableau blackjack](docs/fr/tableau-blackjack/index.html).

From this folder:

```bash
python3 scripts/tableau_blackjack.py
```

Gambling involves risk. Play responsibly. 18+.

## バカラ ルール

Baccarat rules on the Japanese page are punto banco. The third card is forced. Unless either hand is a natural 8 or 9, the player draws on a two-card total of 0 to 5 and stands on 6 or 7. If the player stands, the banker uses that same split. If the player draws, the banker draws from 0 to 2 always, stands on 3 only when the player's third card is 8, draws on 4 against 2 to 7, on 5 against 4 to 7, on 6 against 6 or 7, and stands on 7.

`scripts/baccarat_rule.py` counts the first coup of a full shoe, with no burn. From 8 decks the denominator is 4,998,398,275,503,360. Player wins 2,230,518,282,592,256 (44.6247%), banker wins 2,292,252,566,437,888 (45.8597%), and the tie is 475,627,426,473,216 (9.5156%). With a 5% commission the banker house edge is 1.0579% of stake. The player bet is 1.2351%. A tie paying 8 to 1 is 14.3596%, and 9 to 1 is 4.8440%. Paying the banker even money, except 0.5 when that hand wins on a total of 6, is 1.4581%.

The table, the counts, and one dealt example are on [バカラ ルール](docs/ja/baccarat-rule/index.html).

From this folder:

```bash
python3 scripts/baccarat_rule.py
```

## ブラックジャック ルール

[ブラックジャック ルール](docs/ja/blackjack-rule/index.html): カードの数え方と1ゲームの流れ、トランプで遊ぶときのやり方。

## ブラックジャック カジノルール

[ブラックジャック カジノルール](docs/ja/blackjack-casino-rule/index.html): ルールごとのハウスエッジと、テーブルの条件を選んで計算できる計算機。

## ブラックジャック ダブルダウン

[ブラックジャック ダブルダウンとは](docs/ja/blackjack-double-down/index.html): ダブルを使う場面と期待値の差を計算する計算機。

## ブラックジャック カウンティング

[ブラックジャック カウンティング](docs/ja/blackjack-counting/index.html): Hi-Loの練習と、シミュレーションで見る有利さと分散。

## ブラックジャック 期待値

[ブラックジャック 期待値](docs/ja/blackjack-ev/index.html): 手札とディーラーのアップカードごとの期待値表と、ゲーム全体の期待値。

## ブラックジャック ベーシックストラテジー表

[ブラックジャック ベーシックストラテジー表](docs/ja/blackjack-basic-strategy/index.html): デッキ数やS17・H17などのルールに合わせて切り替わる基本戦略表。

## ポーカー 役一覧

[ポーカー 役一覧](docs/ja/poker-yaku/index.html): 強い順の表と、5枚・7枚（ホールデム）で全通り数えた出現確率。

## Roulette Tisch

[Roulette Tisch](docs/de/roulette-tisch/index.html): Felder, Einsätze und Auszahlungen am Tisch mit einer Zero, als Schema zum Anklicken.

## Roulette Gewinntabelle

[Roulette Gewinntabelle](docs/de/roulette-gewinntabelle/index.html): Auszahlung, Wahrscheinlichkeit und Hausvorteil jeder Wette, mit La Partage und En Prison.

## Roulette Simulator (DE)

[Roulette Simulator](docs/de/roulette-simulator/index.html): kostenlos drehen ohne Anmeldung, bis 100.000 Coups, mit Statistik gegen die Theorie.

## Roulette Strategie (DE)

[Roulette Strategie](docs/de/roulette-strategie/index.html): Martingale, Fibonacci, D'Alembert und Paroli im Simulator, und warum keins den Hausvorteil schlägt.

## Slot Machine Simulator (DE)

[Slot Machine Simulator](docs/de/slot-machine-simulator/index.html): Walzen und Auszahlungstabelle einstellen, RTP und Volatilität berechnen und simulieren.

## Spielautomaten Auszahlungsquote (DE)

[Spielautomaten Auszahlungsquote](docs/de/spielautomaten-auszahlungsquote/index.html): was das Gesetz verlangt und wie die Steuer den RTP senkt.

## Roulette Kessel (DE)

[Roulette Kessel](docs/de/roulette-kessel/index.html): Zahlenfolge des Kessels, Nachbarn und Kesselsätze mit Trefferchance.

## Blackjack Basic Strategy (DE)

Wie stark die Grundstrategie den Hausvorteil senkt und warum das Spiel trotzdem nicht profitabel wird: Simulation von vier Spielweisen, die teuersten Fehler in Euro und ein Rechner für den erwarteten Verlust. Seite: [Blackjack Basic Strategy](docs/de/blackjack-basic-strategy/index.html).

## Blackjack Split (DE)

[Blackjack Split: wann teilen](docs/de/blackjack-split/index.html): Split-Tabelle mit und ohne DAS und Erwartungswert jedes Splits.

## Blackjack Kartenwerte (DE)

[Blackjack Kartenwerte](docs/de/blackjack-kartenwerte/index.html): Ass, Bildkarten und Zahlen, Rechner für die Hand und Wahrscheinlichkeiten der Startsummen.

## Kartenzählen beim Blackjack (DE)

[Kartenzählen beim Blackjack](docs/de/kartenzaehlen-blackjack/index.html): Hi-Lo, True Count, Zähltrainer und Simulation zu Vorteil und Ruinrisiko.

## Blackjack Simulator (DE)

[Blackjack Simulator](docs/de/blackjack-simulator/index.html): Millionen Hände nach deinen Tischregeln, echter Hausvorteil und ganze Spielabende.

## Machine à sous

[Machine à sous](docs/fr/machine-a-sous/index.html) : générateur aléatoire, table de paiement et RTP d'une machine d'essai à 95 %.

## Tabella blackjack

[Tabella blackjack](docs/it/tabella-blackjack/index.html): strategia base europea e americana con le regole del tavolo da scegliere. Script: `scripts/tabella_blackjack.py`.

## Vidéo poker gratuit (FR)

[Vidéo poker gratuit](docs/fr/video-poker/index.html) : Jacks or Better sans mise, conseil des cartes à garder et taux de retour de la table 9/6.

## Règles du blackjack (FR)

[Règles du blackjack](docs/fr/regles-du-blackjack/index.html) : déroulé d'une partie selon l'arrêté du 14 mai 2007, assurance, abandon et ce que coûte chaque règle en avantage maison.

## Valeur des cartes au blackjack (FR)

[Valeur des cartes au blackjack](docs/fr/valeur-cartes-blackjack/index.html) : as à 1 ou 11, figures à 10 points, calculateur de main et probabilités exactes des totaux de départ.

## Table probabilité blackjack (FR)

[Table probabilité blackjack](docs/fr/probabilites-blackjack/index.html) : chances exactes du croupier selon sa carte visible, S17 et H17, et calculateur.

## Side bet blackjack (FR)

[Side bet blackjack](docs/fr/side-bet-blackjack/index.html) : 21+3 et paires parfaites, avantage du casino selon la table de gains.

## Simulateur de blackjack (FR)

[Simulateur de blackjack](docs/fr/simulateur-blackjack/index.html) : table française sans carte cachée ou américaine, conseils de stratégie de base, millions de mains simulées et graphique de bankroll.

## Compter les cartes au blackjack (FR)

[Compter les cartes au blackjack](docs/fr/compter-les-cartes-blackjack/index.html): Hi-Lo, exercice, avantage réel sans carte cachée et risque de ruine.

## Simulateur de roulette (FR)

[Simulateur de roulette](docs/fr/simulateur-roulette/index.html) : roue à un zéro avec la partage, jusqu'à 100 000 tours, sorties comparées à la théorie et test du khi-deux.

## Tapis de roulette (FR)

[Tapis de roulette](docs/fr/tapis-roulette/index.html): table à un zéro à cliquer, nom officiel de chaque mise, paiement et probabilité.

## Slot demo (IT)

[Slot demo](docs/it/slot-demo/index.html): come funziona la modalità demo, RTP della demo e una slot didattica con tre versioni da provare.

## Gates of Olympus (IT)

[Gates of Olympus slot](docs/it/gates-of-olympus/index.html): RTP ufficiale del 96,50%, moltiplicatore totale con un esempio e vincita massima delle quattro versioni.

## Sweet Bonanza (IT)

[Sweet Bonanza slot](docs/it/sweet-bonanza/index.html): RTP ufficiale del 96,48%, alta volatilità, confronto con 1000, 2500 e Super Scatter e simulatore di sessioni.

## Sugar Rush (IT)

[Sugar Rush slot](docs/it/sugar-rush/index.html): RTP ufficiale del 96,50%, vincita massima di 5.000x e calcolo della perdita attesa.

## Starburst (IT)

[Starburst slot machine](docs/it/starburst/index.html): RTP ufficiale NetEnt, volatilità e perché le vincite sono frequenti.

## Mega Moolah (IT)

[Mega Moolah slot machine](docs/it/mega-moolah/index.html): quanta parte dell’RTP finisce nel jackpot progressivo, con calcolatore.

## Regole blackjack (IT)

[Regole blackjack](docs/it/regole-blackjack/index.html): come si gioca una mano passo per passo, le mosse, il pagamento 3 a 2 e le regole dei casinò di Venezia e Campione

## Valore carte blackjack (IT)

[Valore carte blackjack](docs/it/valore-carte-blackjack/index.html): quanto valgono asso, figure e numeri e probabilità delle prime due carte.

## Simulatore blackjack (IT)

[Simulatore blackjack](docs/it/simulatore-blackjack/index.html): allenatore con consiglio di strategia e simulazione di milioni di mani.

## Contare le carte a blackjack (IT)

[Come contare le carte a blackjack](docs/it/contare-carte-blackjack/index.html): Hi-Lo, running count e true count, trainer e vantaggio reale con la sua varianza.

## Simulatore di roulette (IT)

[Simulatore di roulette](docs/it/simulatore-roulette/index.html): ruota europea, francese e americana con statistiche accumulate contro la teoria.

## Come si gioca alla roulette (IT)

[Come si gioca alla roulette](docs/it/come-si-gioca-roulette/index.html): un giro passo per passo e un tappeto di prova.

## Roulette francese (IT)

[Roulette francese](docs/it/roulette-francese/index.html): regole, la partage, en prison e probabilità di ogni puntata.

## Orfanelli roulette (IT)

[Orfanelli alla roulette](docs/it/orfanelli-roulette/index.html): gli 8 numeri, la puntata da 5 fiche, quanto paga ogni numero e il vantaggio del 2,70%.

## Roulette tavolo (IT)

[Roulette tavolo](docs/it/tavolo-roulette/index.html): il tappeto da cliccare con nome, pagamento e probabilità di ogni puntata.

## Permanenze roulette (IT)

[Permanenze roulette](docs/it/permanenze-roulette/index.html): 10 milioni di giri simulati, CSV e test statistici su numeri caldi e ritardi.

## Sistema roulette (IT)

[Sistema roulette matematicamente infallibile?](docs/it/sistema-roulette/index.html): i sistemi di progressione alla prova di simulatore e calcoli esatti.

## Video poker gratis (IT)

[Video poker gratis](docs/it/video-poker/index.html): Jacks or Better con consiglio sulle carte da tenere e ritorno 9/6 al 99,54%.

## Simulatore di poker (IT)

[Simulatore di poker](docs/it/simulatore-poker/index.html): equity di Texas Hold'em con simulazione Monte Carlo e margine di errore.

## Roulette casino

[Roulette casino](docs/fr/roulette-casino/index.html) : roulette française, européenne et américaine comparées, la partage, en prison, paiements et avantage de la maison.

## Roulette française

[Roulette française](docs/fr/roulette-francaise/index.html) : la partage et la prison calculées, annonces voisins du zéro, tiers et orphelins.

## カジノ ルーレット

[カジノ ルーレット](docs/ja/casino-roulette/index.html): 賭け方ごとの配当と確率、ヨーロピアン・アメリカン・フレンチの控除率。

## Questions

### What is a slot RTP database?

A list of studio RTP figures you can check, with the page and the date. Not a ranking of casinos, and not a staking plan.

### Which slots have the highest RTP in this file?

Book of 99 at 99% and Mega Joker at 99.00%, then Jackpot 6000 at 98.90% with the studio’s “up to” wording, then Blood Suckers at 98.00%.

### Does a high RTP mean the game pays you?

No. At 99.00% the house edge is 1.00 point over a very long run. A hundred spins is not that run, and no bet pattern changes the RTP.

### What is RTP in slots?

The long-run share of stakes returned as prizes. On a 96% figure the house edge is 4 points. A 100-spin sample is not that share.

### What does a Kelly criterion calculator stake when the edge is negative?

Nothing. For a binary bet the fraction is (b·p − q) / b, and a non-positive result is printed as a stake of 0. Bet size does not change a slot’s RTP.

### What is a blackjack chart on this site?

The German page Blackjack Tabelle. Hard hands, soft hands, and pairs, written by the script for the rules you select. It is not a staking system, and the 8-deck return cited there stays negative.

### What does the roulette simulator stake with real money?

Nothing. The Polish page Ruletka online uses virtual chips. A standard bet still has expectation −1/37 or −1/19, and doubling the stake does not move that fraction.

### What is the house edge on the French blackjack page?

−0.004304 per unit under the eight-deck rules named there, so 0.4304% of stake. A natural is 32/663 on one deck. Insurance in an infinite shoe is −1/13. Neither basic strategy nor a bigger stake after a loss flips the sign.

### What is the house edge on the Spanish blackjack page?

0.4304% of stake under the eight-deck rules named there, the sign flip of −0.004304 per unit. A natural is 256/5395 on eight decks. A 6 to 5 payout removes 1.39 points of player return. Insurance in an infinite shoe stays −1/13.

Banner file: `assets/banner.webp`, 1280×640. The social preview image is set by hand in the repository settings.
