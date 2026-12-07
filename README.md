# Pantry Tracker — Client Version

## The client and the problem

The client is a fictional household checking its pantry before shopping. The tool answers how many unopened packages are on hand, which products are at or below their restocking level, and how many packages to buy for a short shopping plan. The inventory is fictional; the complete Project Overview and its exact planning wording were not supplied. The shopping plan here uses packages needed per day and days to plan.

## Run and edit

1. Keep `app.py` and `pantry.csv` in the same folder. Install Python 3; no packages are needed.
2. Run `python app.py` (or `py app.py` on Windows).
3. Enter a menu number. For questions, try `how many cans of corn do we have?` or `what is low?`. For the shopping plan, choose an item, then enter unopened packages needed per day and a number of days. The plan calculates `max(packages per day × days − packages on hand, 0)`.
4. Edit `pantry.csv` in Excel or Google Sheets and save as CSV UTF-8, preserving the six column names and their order. Restart the program to reload edits. Use a separate row for each product. Quantities and low stock levels must be nonnegative whole numbers; dates must be valid `YYYY-MM-DD` dates. The sample has 32 rows. A missing or damaged CSV gives a helpful message and the menu exits safely.

The fields are `item`, `category`, `quantity`, `low_stock_level`, `best_by_date`, and `unit`. Quantity is unopened packages, not servings. The plan assumes each package has the same size and does not change inventory or record purchases. If an item search matches several products, the plan asks which one to use. Low stock means quantity is at or below its threshold. Best-by dates describe quality; they do not decide whether food is safe to eat. See [USDA Food Product Dating](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/food-product-dating).

## Sample use

```text
Household Pantry Tracker — fictional sample pantry
1. Find an item
2. Ask a question
3. Plan shopping
4. Quit
Choose 1–4: 2
Ask a question: how many cans of corn do we have?
Canned Corn
  On hand: 12 cans
  Category: Vegetables
  Low-stock level: 4 cans
  Best by: 2028-06-30
  Status: In stock

Choose 1–4: 3
Item (for example, Canned Corn): Canned Corn
How many cans of Canned Corn do you need per day? 5
How many days are you planning for? 3
Canned Corn: need 15 cans for 3 days; 12 on hand; buy 3 cans.
```

The numbered menu appears again after each action. Enter `4` to quit. Question matching uses words, simple plurals, and the beginning of product words. It is not a general conversation system. For example, `pea` finds both Canned Peas and Canned Peaches, so it displays them separately.

## Test Results

Executed December 7, 2026 with `python -m unittest -q test_app.py`. Each menu case below starts a fresh process. The full recorded outputs and supplied inputs are in `TEST_TRANSCRIPT.txt`. `Pass` means the output contained the reported result and the program exited cleanly; the CSV tests check loaded values directly.

| What you typed or changed | Expected result | Actual result | Pass or fail |
| --- | --- | --- | --- |
| Menu 1, `Canned Corn` | 12 cans | On hand: 12 cans | Pass |
| Menu 1, `  CANNED    CORN  ` | Ignore case and spaces | On hand: 12 cans | Pass |
| Menu 2, `how many cans of corn do we have?` | Plain-language quantity | On hand: 12 cans | Pass |
| Menu 2, `HOW MUCH PEANUT BUTTER DO WE HAVE?` | Question ignores case | On hand: 5 jars | Pass |
| Menu 2, `how many beans do we have?` | Plural finds several beans | Multiple items match | Pass |
| Menu 2, `what is low?` | Includes zero-count spinach | Canned Spinach: 0 cans | Pass |
| Menu 2, `how many rice do we have?` | Rice varieties listed | Brown Rice: 2 bags | Pass |
| Menu 2, `how many pea do we have?` | Partial product match | Multiple items match | Pass |
| Menu 1, `cornmeal` | Do not match corn inside cornmeal | No matching item found | Pass |
| Menu 2, `how many dragon fruit do we have?` | Helpful unsupported answer | Example corn question shown | Pass |
| Menu 2, `what is the weather?` | Explain supported questions | Supported-question help shown | Pass |
| Menu 1, blank | Help with no item | No matching item found | Pass |
| Menu `9` | Ask for a valid choice | Choose 1, 2, 3, or 4 | Pass |
| Menu `abc` | Ask for a valid choice | Choose 1, 2, 3, or 4 | Pass |
| Plan: corn, 2 per day, 3 days | Stock covers 6 | Buy 0 cans | Pass |
| Plan: corn, 3 per day, 4 days | Exact boundary at 12 | Buy 0 cans | Pass |
| Plan: corn, 5 per day, 3 days | Short by 3 | Buy 3 cans | Pass |
| Plan: `thirty`, `-5`, `0`, then 2 per day | Reprompt three times | Three clear reprompts, then plan | Pass |
| Plan: invalid days `nope`, `-3`, then 3 | Reprompt for days | Plan for 3 days | Pass |
| Plan: `Rice`, invalid choice 9, then 2 | Choose from multiple matches | Lists matches; reprompts | Pass |
| Plan: `Dragon Fruit` | No crash on unknown item | No matching item found | Pass |
| Menu 4 | Exit | Goodbye! | Pass |
| CSV file missing | No crash | Clear data-file message; empty list | Pass |
| CSV damaged (header, integer, date, extra column) | No crash | Clear data-file message; empty list | Pass |
| CSV quantity edited to 35 | Use edited CSV | Loaded integer quantity 35 | Pass |
| Input ends in planning submenu | No crash | Goodbye! | Pass |

## User Test

**Classmate test pending.** A classmate who did not write this program has not used the menu in this environment; no observation or change is claimed. Before submitting, ask them to perform these three tasks without guidance: (1) find how many cans of corn are on hand, (2) find what is low, and (3) plan how many cans of corn to buy for three days at five cans per day. Record their exact points of confusion, then change the menu or wording accordingly and record what changed here. If they encountered no confusion, record that truthfully. Rerun `python -m unittest -q test_app.py` after any code change.

| Task | What confused the classmate | Change made after test |
| --- | --- | --- |
| Find quantity | To be completed after real test | To be completed |
| Find low stock | To be completed after real test | To be completed |
| Plan shopping | To be completed after real test | To be completed |

## Version history

The included Git history has a `main` setup commit, a `core` milestone commit, and this `client-version` branch. The original `TEST_TRANSCRIPT.txt` contained Milestone 1 and 2 runs; this branch records Milestone 3 runs. No public GitHub repository was created or pushed here. To publish, create a public repository in your own GitHub account and push `main`, `core`, and `client-version` after reviewing the sample data and commit identity. Compare this shopping plan with the full Project Overview if its wording becomes available.
