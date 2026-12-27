# Sundry demand forecaster

A small system for ordering hotel sundries from who is booked, not from a guess.

**This is a demo rebuild.** It is not the original system, and it holds no real business, guest or staff records. The sales history is simulated and scaled to published hotel averages, so its outputs say nothing about any real hotel's results.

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
4. The order is the forecast plus a buffer for past error, minus stock on hand, in whole boxes.
5. Short-dated items are capped at what can sell before they expire, and rounded down to whole boxes.
6. For each item it shows how many days one box lasts at the forecast, and flags a box or stock that could expire before it is used.

## Where the numbers come from

- Pantry sales of $1.14 per occupied room: [14-hotel report, 2020](https://www.prnewswire.com/news-releases/impulsify-grab--go-retail-technology-helps-dimension-development-increase-the-value-of-their-portfolio-301170936.html)
- About $5 per item, energy drinks 18% and candy 8% of sales: [GrabScanGo hotel market guide](https://grabscango.com/hotel-lobby-market-guide/)
- Shelf lives: [ice cream](https://www.foodstoragecheck.com/food/ice-cream) and [frozen pizza](https://www.foodstoragecheck.com/food/pizza) (USDA FoodKeeper figures), [Hot Pockets](https://www.nestleprofessional.us/sites/default/files/2021-11/pegnpr_20013_hotpockets_brochure_vfa2_hr2_0.pdf), [energy drinks](https://www.stilltasty.com/Fooditems/index/19065), [cup noodles](https://www.nissin.com/jp/customer/faq/67/), [candy](https://www.crunchbar.com/faqs), [salads](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)
- Common box sizes: [ice cream](https://www.unileverfoodsolutions.us/product/ben-jerry-s-half-baked-8-x-16-oz-1-EN-879330.html), [energy drinks](https://www.webstaurantstore.com/red-bull-8-4-oz-can-original-energy-drink-case/115REDBL8.html), [candy](https://www.bjs.com/product/snickers-chocolate-candy-bars-peanut-full-size-48-ct186-oz/281079/), [Hot Pockets](https://www.nestleprofessional.us/hot-pockets-pepperoni-pizza-sandwich-12-x-8-oz), [noodles](https://www.bjs.com/product/nissin-cup-noodles-chicken-flavor-ramen-noodle-soup-ready-in-minutes-cup-noodles-24-pk225-oz/3000000000001124104/), [pizza](https://www.webstaurantstore.com/red-baron-individually-wrapped-deep-dish-singles-pepperoni-pizza-5-12-case-case/878SCH73069.html), [salads](https://www.gfsstore.com/products/827150/)
- **Estimates, with no published figure:** demand for ice cream, Hot Pockets, noodles, pizza and salads (an even split of the sales left over), everything about school groups, and the safety buffer.

Demand per item is sales per occupied room divided by item price, times that item's share of sales. Shares are shares of dollars, so using them for units assumes similar prices.

## Files

| File | What it does |
| --- | --- |
| `forecast.py` | Model and ordering rule |
| `generate_data.py` | Makes the synthetic sales history in `data/` |
| `build_demo.py` | Refits the model and writes `model.js` for the page |
| `index.html`, `app.js` | The browser demo |
| `tests/` | `python -m unittest discover tests` |
