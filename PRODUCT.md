# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: recruiters and developers who open this portfolio project, try one prediction and judge its quality in a minute or two. They may not know betting terms.
Secondary: people interested in football data, who compare the model with the bookmaker.

## Product Purpose

A one-page tool. The visitor enters bookmaker odds and the Asian handicap of a match, and a CatBoost model returns the probability that the home team does not lose (win or draw). Success: a first-time visitor understands what is predicted, gets a prediction without help and can read the answer.

## Positioning

The model needs only six bookmaker numbers, and it is the visible end of a complete pipeline: raw CSV files, a MySQL star schema, model training, an API and this app.

## Operating Context

Opened from the GitHub README or run locally with Docker Compose, on a desktop or a phone. The data statistics in the footer need the database; predictions do not.

## Capabilities and Constraints

- Inputs: average odds (home, away), highest odds (home, draw, away) and the Asian handicap. Their limits come from the API schema.
- Outputs: probability of home win or draw, probability of a home win or draw implied by the best odds (`1 / max_home + 1 / max_draw`, at most 1), and a value bet flag.
- Both probabilities cover a home win or a draw, so they can be compared. The value bet flag has not been tested on past results, and the interface must not promote it as advice.
- The API reports how much each input influences the model, and the test AUC (0.72).
- Layout and labels may change. The API and the model stay as they are.

## Evidence on Hand

- 8,621 matches from five leagues, seasons 2020/21 to 2024/25, from a public Kaggle dataset.
- Test AUC 0.716, accuracy 0.712 (always predicting "home no lose" gives 0.685).
- There are no users, testimonials or betting returns to quote. Do not invent any.

## Product Principles

- Say what the number means in plain words.
- The form is the product: it is usable at once, without an introduction.
- Be honest about the limits of the model.

## Accessibility & Inclusion

Works with a keyboard and a screen reader, and from 320 px wide. Text contrast meets WCAG AA.
