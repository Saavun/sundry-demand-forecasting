# Sundry demand forecaster

A small system for ordering hotel sundries from who is booked, not from a guess.

**This is a demo rebuild on made-up sample data.** It is not the original system, and it holds no real business, guest or staff records. The sales figures, shelf lives and buffer are invented, so its outputs say nothing about real results.

## Try it

Live demo: https://saavun.github.io/sundry-demand-forecasting/

Or open `index.html` from a download of this repo. Set next week's regular-guest and school-group room-nights and read the suggested order.

From the command line (Python 3, no packages needed):

```
python forecast.py --regular 300 --school 80
```

## How it works

1. Past weekly sales are paired with room-nights, split into regular guests and school groups.
2. For each item, least squares estimates units sold per room-night for each guest type.
3. Next week's bookings give a forecast.
4. The order is the forecast plus a buffer for past error, minus stock on hand.
5. Short-dated items are capped at what can sell before they expire.

## Files

| File | What it does |
| --- | --- |
| `forecast.py` | Model and ordering rule |
| `generate_data.py` | Makes the synthetic sales history in `data/` |
| `build_demo.py` | Refits the model and writes `model.js` for the page |
| `index.html`, `app.js` | The browser demo |
| `tests/` | `python -m unittest discover tests` |
