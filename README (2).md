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
7. For every month of the latest simulated year it lists the most popular soda, energy drink, chips and candy.

## Where the numbers come from

- Pantry sales of $1.14 per occupied room: [14-hotel report, 2020](https://www.prnewswire.com/news-releases/impulsify-grab--go-retail-technology-helps-dimension-development-increase-the-value-of-their-portfolio-301170936.html)
- About $5 per item, and shares of sales for water 22%, energy drinks 18%, salty snacks 15%, candy 8% and all beverages 50%: [GrabScanGo hotel market guide](https://grabscango.com/hotel-lobby-market-guide/)
- Shelf lives: [ice cream](https://www.foodstoragecheck.com/food/ice-cream), [frozen pizza](https://www.foodstoragecheck.com/food/pizza), [Hot Pockets](https://www.nestleprofessional.us/sites/default/files/2021-11/pegnpr_20013_hotpockets_brochure_vfa2_hr2_0.pdf), [water](https://www.niagarawater.com/faq), [soda](https://www.stilltasty.com/Fooditems/index/18171), [diet soda](https://www.stilltasty.com/fooditems/index/17095), [energy drinks](https://www.stilltasty.com/Fooditems/index/19065), [chips](https://stilltasty.com/Fooditems/index/18078), [cup noodles](https://www.nissin.com/jp/customer/faq/67/), [candy](https://www.crunchbar.com/faqs), [salads](https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)
- Common box sizes: [soda](https://www.target.com/p/coca-cola-24pk-12-fl-oz-cans/-/A-13219265), [Red Bull](https://www.webstaurantstore.com/red-bull-8-4-oz-can-original-energy-drink-case/115REDBL8.html), [Monster](https://www.samsclub.com/ip/monster-energy-drink-24-16-oz/7084781123), [Lay's](https://www.webstaurantstore.com/lays-classic-potato-chips-15-oz-case/113979950.html), [Doritos](https://www.webstaurantstore.com/doritos-1-75-oz-bag-of-nacho-cheese-flavored-tortilla-chips-case/113979994.html), [Snickers](https://www.bjs.com/product/snickers-chocolate-candy-bars-peanut-full-size-48-ct186-oz/281079/), [M&M's](https://www.costco.com/p/-/mms-chocolate-candy-peanut-full-size-174-oz-48-count/100402653), [Reese's](https://shop.hersheys.com/our-brands/reeses/reeses-peanut-butter-cups/034000004409.html), [Skittles](https://www.costco.com/p/-/skittles-bite-size-candy-217-oz-36-count/100409651), [ice cream](https://www.unileverfoodsolutions.us/product/ben-jerry-s-half-baked-8-x-16-oz-1-EN-879330.html), [Hot Pockets](https://www.nestleprofessional.us/hot-pockets-pepperoni-pizza-sandwich-12-x-8-oz), [noodles](https://www.bjs.com/product/nissin-cup-noodles-chicken-flavor-ramen-noodle-soup-ready-in-minutes-cup-noodles-24-pk225-oz/3000000000001124104/), [pizza](https://www.webstaurantstore.com/red-baron-individually-wrapped-deep-dish-singles-pepperoni-pizza-5-12-case-case/878SCH73069.html), [salads](https://www.gfsstore.com/products/827150/). Every soda, energy flavor and water is taken as 24 per case, and every chip flavor as 64.
- **Estimates:** the split between brands and flavors, the monthly favorites (simulated sales), soda's share (what is left of beverages), demand for ice cream, Hot Pockets, noodles, pizza and salads, everything about school groups, and the safety buffer.

Demand per item is sales per occupied room divided by item price, times that item's share of sales. Shares are shares of dollars, so using them for units assumes similar prices.

## Files

| File | What it does |
| --- | --- |
| `forecast.py` | Model and ordering rule |
| `generate_data.py` | Makes the synthetic sales history in `data/` |
| `build_demo.py` | Refits the model and writes `model.js` for the page |
| `index.html`, `app.js` | The browser demo |
| `tests/` | `python -m unittest discover tests` |
