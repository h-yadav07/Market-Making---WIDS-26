"""
Week 1 warm-up 🔥  (do this before the order book)

Part A: four small Python classes. Your order book in this week is built out of classes,
        so get comfy with them here first.
Part B: five short pandas functions. You'll use these to study your book's trades.

Replace every `raise NotImplementedError` with your code.
Check your work any time with:   pytest week1 -k warmup

Keep learn/cheatsheet.pdf open while you work. Google is fine too. 🙂
"""

import numpy as np
import pandas as pd


# ====================== Part A: Python classes ======================

class Quote:
    """A market quote: the best bid and the best ask.

    Example:
        q = Quote(99.5, 100.0)
        q.bid          -> 99.5
        q.mid()        -> 99.75
        q.spread()     -> 0.5
        q.is_crossed() -> False
    """

    def __init__(self, bid, ask):
        self.bid = bid
        self.ask = ask
        

    def mid(self):
        """Halfway between bid and ask."""
        return (self.ask + self.bid)/2
        

    def spread(self):
        """ask - bid."""
        return self.ask - self.bid
      

    def is_crossed(self):
        """True if bid >= ask. A real book is never crossed: those orders would have traded!"""
        return (self.bid>=self.ask)


class Order:
    """An order with an id that is given out automatically: 1, 2, 3, ...

    Every new Order gets the next id, no matter which side it is on.
    Use a CLASS variable (shared by all orders), not an instance variable.

    Example:
        Order.next_id = 1                 # reset the counter
        a = Order("buy", 100.0, 5)
        b = Order("sell", 101.0, 3)
        a.id, b.id       -> 1, 2
        a.side, a.price, a.qty -> "buy", 100.0, 5
        a.is_buy()       -> True

    A side that isn't "buy" or "sell", or a qty <= 0, should raise ValueError.
    Hint: raise ValueError("some message")
    """

    next_id = 1   # the class variable: the id the NEXT order will get

    def __init__(self, side, price, qty):
       if side not in ("buy","sell"):
           raise ValueError("side must be buy or sell")
       if qty <= 0:
            raise ValueError("quantity must be positive")
       self.side = side
       self.price = price
       self.qty = qty
       self.id= Order.next_id
       Order.next_id+=1


    def is_buy(self):
        return self.side=='buy'

class Account:
    """A trader's account: cash and position (how many shares you hold).

    Buying spends cash and increases position; selling does the opposite.
    You are allowed to go short (negative position) and to have negative cash.

    Example:
        acc = Account(cash=1000)
        acc.buy(100.0, 3)    # cash 700, position 3
        acc.sell(110.0, 1)   # cash 810, position 2
        acc.value(105.0)     -> 810 + 2 * 105 = 1020.0

    buy/sell with qty <= 0 should raise ValueError.
    """

    def __init__(self, cash=0.0):
       self.cash = cash
       self.position = 0

    def buy(self, price, qty):
        if qty<=0 :
            raise ValueError
        self.cash -= price*qty
        self.position+=qty
        
    def sell(self, price, qty):
        if qty<=0 :
                    raise ValueError
        self.cash += price*qty
        self.position  -=qty
    def value(self, mark_price):
        """Cash plus position valued at `mark_price` (we'll use the mid price)."""
        return self.cash + self.position*mark_price

class LimitedAccount(Account):
    """An Account with a position limit, like a real market maker has.

    After any trade, abs(position) must stay <= limit. If a buy or sell would
    break the limit, raise ValueError and change NOTHING (cash and position stay the same).

    Example:
        acc = LimitedAccount(cash=0, limit=5)
        acc.buy(100.0, 4)    # fine, position 4
        acc.buy(100.0, 2)    # ValueError: position would be 6
        acc.sell(100.0, 9)   # fine, position -5

    Hint: only override buy and sell. Do the check, then let the parent class do the
    actual trade with super().buy(price, qty). Don't copy Account's code.
    """

    def __init__(self, cash=0.0, limit=10):
        super().__init__(cash)
        self.limit = limit

    def buy(self, price, qty):
        if self.position + qty > self.limit:
            raise ValueError
        else:
            super().buy(price,qty)
    def sell(self, price, qty):
        if (self.position - qty)*-1 > self.limit:
            raise ValueError
        else:
            super().sell(price,qty)

# ====================== Part B: pandas ======================
# A "trade" below is a dict like {"price": 100.0, "qty": 5, "side": "buy"}.
# `side` is the side of the person who sent the incoming order.
# Try to avoid for loops in Part B: use column maths, masks and groupby.

def trades_to_df(trades):
    """Turn a list of trade dicts into a DataFrame with columns
    price, qty, side, value   (value = price * qty, a new column you add).

    Example:
        trades_to_df([{"price": 100.0, "qty": 2, "side": "buy"},
                      {"price": 101.0, "qty": 1, "side": "sell"}])
             price  qty  side  value
          0  100.0    2   buy  200.0
          1  101.0    1  sell  101.0

    An empty list should still give a DataFrame with those four columns (and no rows).
    Hint: pd.DataFrame(trades, columns=[...]) keeps the columns even when trades is [].
    """
    given = pd.DataFrame(trades,columns=['price','qty','side','value'])
    given.value = given.price*given.qty
    return given


def big_trades(df, min_qty):
    """Return only the rows with qty >= min_qty (keep all columns).

    Hint: a boolean mask, df[df["qty"] >= ...]
    """
    return df[df.qty >= min_qty]

def volume_by_side(df):
    """Return the total qty for each side, as a dict like {"buy": 7, "sell": 3}.
    Only sides that appear in df need to be in the dict.

    Hint: df.groupby("side")["qty"].sum() gives a Series; .to_dict() turns it into a dict.
    """
    a1 = df[df['side'] == 'buy']['qty'].sum()
    a2 = df[df['side'] == 'sell']['qty'].sum()
    d = {}
    if a1>0 :
        d['buy'] = a1
    if a2>0 :
        d['sell'] = a2
    return d

def vwap(df):
    """Volume-weighted average price: sum(price * qty) / sum(qty).
    Return None if df has no rows.

    Example: trades of 2 @ 100 and 1 @ 103  ->  (200 + 103) / 3 = 101.0
    """
    if df.empty:
        return None
    else:
        return (df.price * df.qty).sum() / df.qty.sum()


def running_position(df):
    """Your position after each trade, if YOU were the one sending every order:
    a buy adds qty, a sell subtracts qty. Start from 0.

    Return a pandas Series with one value per trade (same index as df).

    Example: sides [buy, buy, sell], qty [5, 2, 4]  ->  [5, 7, 3]
    Hint: np.where(df["side"] == "buy", df["qty"], -df["qty"]), then .cumsum()
    """
    initial = 0
    def executer(row):
        nonlocal initial
        if row.side == 'buy':
            initial+=row.qty
            return initial
        else:
            initial-=row.qty
            return initial
    return df.apply(executer , axis = 1 )