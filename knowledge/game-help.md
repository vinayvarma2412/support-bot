# Least Count Rush game help

Source: `frontend/lib/app/data/help.dart`. The tie-scoring section distinguishes offline and online play using the corresponding scoring code.

## What is Least Count Rush?

Least Count Rush is a strategy card game for 2 to 6 players. The goal is to finish with the lowest hand score. Players start with seven cards and take turns discarding and drawing to reduce their score. You can play a single round or a multi-round tournament.

## Objective

Aim to finish with the lowest hand score. Plan your discards and draws to reduce the total value of the cards in your hand.

## Players, decks, and dealing

- Each game supports 2 to 6 players.
- With 2 players, use one deck of 52 standard cards plus 2 Jokers, for 54 cards total.
- With 3 to 6 players, use two decks with 104 standard cards plus 2 Jokers, for 106 cards total.
- Each player is dealt 7 cards. One card starts the face-up discard pile, and a separate card is revealed to set the wild rank for the round.

## Card values and hand scoring

- An Ace is normally worth 1 point.
- Number cards from 2 through 9 are worth their face value.
- 10, Jack, Queen, and King are worth 10 points each.
- A printed Joker is worth 0 points.

## Revealed Joker and wild cards

Cards that match the revealed card's rank are wild and count as 0 points. If the revealed card is a printed Joker, all Aces are wild and count as 0 points for that round. Printed Jokers always count as 0.

## Taking a turn and skipping the draw

Discard one or more cards. If you discard multiple cards, they must share the same rank, and their suits can differ. For example, you can discard two Kings of different suits together.

Then draw one card from the deck or pick up the previous player's top discard. If the rank you discard matches the rank already on top of the discard pile, you may skip drawing a card.

## Declaring and wrong-show penalty

You can declare on your turn before discarding if your hand score is 10 or less. A wrong declaration carries a 40-point penalty.

## Tied scores and zero-score declarations

In online play, if the declaring player ties for the lowest hand score, they win the round and each other player tied with them receives a 1-point penalty. This includes a tie at zero.

In offline tournament scoring, if the declaring player and another active player both have zero, the declaring player receives a 40-point wrong-show penalty and the other zero-score player receives 0 points. For other ties at the lowest score with the declaring player, the other tied player receives a 1-point penalty.

## Tournament setup, leaving, and winning

Set a score limit when starting a tournament. The in-app help gives 50 to 400 as an example range. A player is eliminated when their tournament total goes above the score limit. Voluntarily leaving takes that player out of the tournament. The last remaining player is the tournament champion.

## Tips for winning

- Pay attention to the cards other players discard.
- Keep low-value cards to reduce your hand score.
- Use Jokers and matched discards to reduce your total.
